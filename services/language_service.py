import os
import re
import json
import logging
from typing import Dict, Any, Optional, Tuple, List

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from services.llm_config import TRANSLATION_MODEL

logger = logging.getLogger(__name__)

ARABIC_PATTERN = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')

# Workshop terms that a literal translation gets wrong or makes ambiguous (for
# example "bead" and "rim edge" both becoming \u0627\u0644\u062D\u0627\u0641\u0629). Kept free of braces, since
# it is part of a prompt template.
ARABIC_GLOSSARY = """\
- tire bead: \u062D\u0627\u0641\u0629 \u0627\u0644\u0625\u0637\u0627\u0631
- bead roller: \u0628\u0643\u0631\u0629 \u062D\u0627\u0641\u0629 \u0627\u0644\u0625\u0637\u0627\u0631
- rim: \u0627\u0644\u062C\u0646\u0637
- rim edge: \u0637\u0631\u0641 \u0627\u0644\u062C\u0646\u0637
- lug nut: \u0635\u0627\u0645\u0648\u0644\u0629 \u0627\u0644\u0639\u062C\u0644\u0629
- valve stem: \u0633\u0627\u0642 \u0627\u0644\u0635\u0645\u0627\u0645
- valve core: \u0644\u0628 \u0627\u0644\u0635\u0645\u0627\u0645
- valve stem cap: \u063A\u0637\u0627\u0621 \u0627\u0644\u0635\u0645\u0627\u0645
- wing nut: \u0635\u0627\u0645\u0648\u0644\u0629 \u0641\u0631\u0627\u0634\u0629
- tire changer: \u062C\u0647\u0627\u0632 \u0641\u0643 \u0648\u062A\u0631\u0643\u064A\u0628 \u0627\u0644\u0625\u0637\u0627\u0631\u0627\u062A
- wheel balancer: \u062C\u0647\u0627\u0632 \u0645\u0648\u0627\u0632\u0646\u0629 \u0627\u0644\u0639\u062C\u0644\u0627\u062A
- torque: \u0639\u0632\u0645 \u0627\u0644\u0631\u0628\u0637
- if equipped: \u0625\u0646 \u0648\u064F\u062C\u062F
- IPA wipe: \u0645\u0646\u062F\u064A\u0644 \u0643\u062D\u0648\u0644 \u0627\u0644\u0623\u064A\u0632\u0648\u0628\u0631\u0648\u0628\u064A\u0644 (IPA)"""


class LanguageService:
    def __init__(self):
        self.llm = None
        self._initialize()

    def _initialize(self):
        openai_key = os.environ.get("OPENAI_API_KEY")
        if not openai_key:
            logger.warning("OPENAI_API_KEY missing. LanguageService disabled.")
            return
        try:
            self.llm = ChatOpenAI(model=TRANSLATION_MODEL, temperature=0)
            logger.info("LanguageService initialized successfully.")
        except Exception as e:
            logger.error(f"LanguageService initialization failed: {e}")

    def detect_language(self, text: str) -> str:
        if ARABIC_PATTERN.search(text):
            return "ar"
        return "en"

    def translate_to_english(self, text: str) -> str:
        if not self.llm:
            return text
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a translator. Translate the following text to English. "
                           "The text may be fully in Arabic or a mix of Arabic and English. "
                           "Return ONLY the English translation, nothing else."),
                ("human", "{text}")
            ])
            chain = prompt | self.llm
            result = chain.invoke({"text": text})
            return result.content.strip()
        except Exception as e:
            logger.error(f"Translation to English failed: {e}")
            return text

    def translate_diagnosis_to_arabic(self, diagnosis_result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not self.llm:
            return None

        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system",
                 "You are a professional translator specializing in automotive and technical content. "
                 "Translate the following JSON diagnostic result from English to Arabic. "
                 "Translate ALL text values: title, section titles, step actions, step details. "
                 "Keep the JSON structure exactly the same. Keep numeric values, image_ref values, and order values unchanged. "
                 "Use these Arabic terms for these English workshop terms:\n" + ARABIC_GLOSSARY + "\n"
                 "Keep abbreviations such as TPMS and 12V in English. "
                 "Translate section titles as definite nouns, for example Remove as الإزالة, Install as التركيب "
                 "and Balance as الموازنة. "
                 "Return ONLY valid JSON, nothing else."),
                ("human", "{json_text}")
            ])
            chain = prompt | self.llm

            json_to_translate = {
                "title": diagnosis_result.get("title", ""),
            }

            if diagnosis_result.get("sections"):
                json_to_translate["sections"] = diagnosis_result["sections"]
            elif diagnosis_result.get("steps"):
                json_to_translate["steps"] = diagnosis_result["steps"]

            result = chain.invoke({"json_text": json.dumps(json_to_translate, ensure_ascii=False)})

            content = result.content.strip()
            if content.startswith("```"):
                content = re.sub(r'^```(?:json)?\s*', '', content)
                content = re.sub(r'\s*```$', '', content)

            translated = json.loads(content)

            diagnosis_result["title"] = translated.get("title", diagnosis_result.get("title", ""))

            if "sections" in translated:
                diagnosis_result["sections"] = translated["sections"]
            elif "steps" in translated:
                diagnosis_result["steps"] = translated["steps"]

            return diagnosis_result

        except Exception as e:
            logger.error(f"Translation to Arabic failed: {e}")
            return None
