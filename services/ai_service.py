import os
import logging
from typing import Dict, Any, cast

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.tools import DuckDuckGoSearchRun
from schemas import DiagnosisResponse, RouterDecision
from prompts import ROUTER_TRIAGE_PROMPT, DIAGNOSIS_SYSTEM_PROMPT, RESEARCH_SYSTEM_PROMPT
from services.llm_config import (DIAGNOSIS_MODEL, DIAGNOSIS_REASONING_EFFORT,
                                 SUPPORT_MODEL, SUPPORT_REASONING_EFFORT)

logger = logging.getLogger(__name__)


class AIService:
    """
    Pure AI logic for generating diagnostic checklists.
    """

    def __init__(self):
        self.llm_structured = None
        self.llm_router = None
        self.llm_researcher = None
        self.search_tool = DuckDuckGoSearchRun()
        self._initialize()

    def _initialize(self):
        """Initialize the LLM with structured output."""
        openai_key = os.environ.get("OPENAI_API_KEY")

        if not openai_key:
            logger.warning(
                "OPENAI_API_KEY missing. AI Service disabled, using fallback.")
            return

        try:
            # 1. Structured Generator
            diagnosis_llm = ChatOpenAI(model=DIAGNOSIS_MODEL,
                                       reasoning_effort=DIAGNOSIS_REASONING_EFFORT)
            self.llm_structured = diagnosis_llm.with_structured_output(
                DiagnosisResponse)

            # 2. Router
            self.llm_router = ChatOpenAI(
                model=SUPPORT_MODEL,
                reasoning_effort=SUPPORT_REASONING_EFFORT
            ).with_structured_output(RouterDecision)

            # 3. Researcher: Chat Completions rejects function tools combined
            # with reasoning effort, so tool calls go through the Responses API.
            self.llm_researcher = ChatOpenAI(
                model=SUPPORT_MODEL,
                reasoning_effort=SUPPORT_REASONING_EFFORT,
                use_responses_api=True
            ).bind_tools([self.search_tool])

            logger.info("AIService initialized successfully.")
        except Exception as e:
            logger.error(f"AIService initialization failed: {e}")

    def route_symptom(self, vehicle_desc: str, symptom: str) -> str:
        """
        Determine if the symptom matches a known case.
        """
        if not self.llm_router:
            return "none"

        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", ROUTER_TRIAGE_PROMPT),
                ("human", f"Vehicle: {vehicle_desc}\nSymptom: {symptom}")
            ])
            chain = prompt | self.llm_router
            result = cast(
                RouterDecision,
                chain.invoke({
                    "vehicle": vehicle_desc,
                    "symptom": symptom
                }))
            return result.case_id

        except Exception as e:
            logger.error(f"AI Routing Error: {e}")
            return "none"

    def _get_fallback_diagnosis(self, vehicle_desc: str,
                                symptom: str) -> Dict[str, Any]:
        """Fast fallback when AI is unavailable."""
        return {
            "title":
            f"General Diagnostic Procedure - {vehicle_desc}",
            "steps": [{
                "order": 1,
                "action": "Safety Isolation",
                "detail":
                "Disconnect 12V negative terminal. Verify HV system lockout.",
                "image_ref": "battery_diagram.svg"
            }, {
                "order": 2,
                "action": "Scan DTCs",
                "detail": "Connect OBDII scanner to check for fault codes.",
                "image_ref": None
            }, {
                "order": 3,
                "action": "Visual Inspection",
                "detail":
                f"Inspect area related to '{symptom}' for damage or loose connections.",
                "image_ref": "fuse_diagram.svg"
            }]
        }

    def diagnose(self, vehicle_desc: str, symptom: str,
                 history_str: str) -> Dict[str, Any]:
        """
        Generate diagnosis using LLM with conversation history context.
        
        Args:
            vehicle_desc: Human-readable vehicle description (e.g., "2023 Tesla Model 3")
            symptom: User's description of the issue
            history_str: Formatted conversation history
            
        Returns:
            Dict with 'title' and 'steps' keys
        """
        if not self.llm_structured:
            return self._get_fallback_diagnosis(vehicle_desc, symptom)

        logger.info(f"Researching symptom: {symptom}")
        research_context = self._research_symptom(vehicle_desc, symptom)

        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", DIAGNOSIS_SYSTEM_PROMPT),
                ("human", "Symptom: {symptom}"),
            ])

            chain = prompt | self.llm_structured

            result = cast(
                DiagnosisResponse,
                chain.invoke({
                    "vehicle": vehicle_desc,
                    "history": history_str,
                    "symptom": symptom,
                    "research_context": research_context
                }))

            return {
                "title": result.title,
                "steps": [step.model_dump() for step in result.steps]
            }

        except Exception as e:
            logger.error(f"AI Diagnosis Error: {e}")
            return self._get_fallback_diagnosis(vehicle_desc, symptom)

    def _research_symptom(self, vehicle_desc: str, symptom: str) -> str:
        """
        Uses the tool-bound LLM to decide on a search query and executes it.
        """
        if not self.llm_researcher:
            return "No external research available."

        messages = [
            ("system", RESEARCH_SYSTEM_PROMPT),
            ("human", f"Vehicle: {vehicle_desc}\nIssue: {symptom}")
        ]

        try:
            # 1. Invoke the LLM (it will return an AIMessage, likely with tool_calls)
            ai_msg = self.llm_researcher.invoke(messages)

            # 2. Check if the LLM successfully decided to call the tool
            if ai_msg.tool_calls:
                # Extract the first tool call (we assume one search is enough for this simple step)
                tool_call = ai_msg.tool_calls[0]
                tool_args = tool_call[
                    "args"]  # e.g., {'query': 'Tesla Model Y black screen reboot TSB'}

                logger.info(f"LLM generated search query: {tool_args}")

                # 3. Execute the actual search tool using the LLM's arguments
                # Note: We return the raw search results to be injected into the diagnosis context
                search_results = self.search_tool.invoke(tool_args)
                return f"Research Data found via web search:\n{search_results}"

            # Fallback if LLM simply chatted instead of searching
            return "The researcher did not perform a search."

        except Exception as e:
            logger.warning(f"Research failed: {e}")
            return "Search unavailable due to error."
