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
