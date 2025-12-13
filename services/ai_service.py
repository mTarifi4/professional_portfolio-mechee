import os
import logging
from typing import Dict, Any, cast

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.tools import DuckDuckGoSearchRun
from schemas import DiagnosisResponse, RouterDecision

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
            logger.warning("OPENAI_API_KEY missing. AI Service disabled, using fallback.")
            return

        try:
            # 1. Base LLM
            base_llm = ChatOpenAI(model="gpt-4o", temperature=0)

            # 2. Structured Generator (Kept strict)
            self.llm_structured = base_llm.with_structured_output(DiagnosisResponse)

            # 3. Router (Kept strict)
            self.llm_router = base_llm.with_structured_output(RouterDecision)

            # 4. Researcher (Allowed to use tools freely) <--- NEW
            # We bind the tool to this instance so it knows it exists
            self.llm_researcher = base_llm.bind_tools([self.search_tool])
            
            logger.info("AIService initialized successfully.")
        except Exception as e:
            logger.error(f"AIService initialization failed: {e}")

    def route_symptom(self, vehicle_desc: str, symptom: str) -> str:
        """
        Determine if the symptom matches a known case.
        """
        if not self.llm_router:
            return "none"
        
        system_prompt = """You are a Triage Agent for Tesla Model Y diagnostics.
        Analyze the user's symptom and check if it matches one of these known issues:

        1. 'black_screen_restart': Screen is black, frozen, or unresponsive. Needs reboot.
        2. 'charge_port_latch': Charging cable is stuck, won't unlock, or port won't open.

        If the symptom clearly matches, return the specific ID.
        If it is vague, ambiguous, or unrelated, return 'none'.
        """
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", f"Vehicle: {vehicle_desc}\nSymptom: {symptom}")
            ])
            chain = prompt | self.llm_router
            result = cast(RouterDecision, chain.invoke({"vehicle": vehicle_desc, "symptom": symptom}))
            return result.case_id
        
        except Exception as e:
            logger.error(f"AI Routing Error: {e}")
            return "none"

            
    def _get_fallback_diagnosis(self, vehicle_desc: str, symptom: str) -> Dict[str, Any]:
        """Fast fallback when AI is unavailable."""
        return {
            "title": f"General Diagnostic Procedure - {vehicle_desc}",
            "steps": [
                {
                    "order": 1,
                    "action": "Safety Isolation",
                    "detail": "Disconnect 12V negative terminal. Verify HV system lockout.",
                    "image_ref": "battery_diagram.svg"
                },
                {
                    "order": 2,
                    "action": "Scan DTCs",
                    "detail": "Connect OBDII scanner to check for fault codes.",
                    "image_ref": None
                },
                {
                    "order": 3,
                    "action": "Visual Inspection",
                    "detail": f"Inspect area related to '{symptom}' for damage or loose connections.",
                    "image_ref": "fuse_diagram.svg"
                }
            ]
        }

    def diagnose(self, vehicle_desc: str, symptom: str, history_str: str) -> Dict[str, Any]:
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
            system_prompt = """You are an expert EV Diagnostic Technician.
Create a diagnostic checklist for: {vehicle}.

CONVERSATION HISTORY:
{history}

RESEARCH CONTEXT (use if relevant):
{research_context}

INSTRUCTIONS:
1. Use the research context above to inform your diagnostic steps when applicable.
2. SAFETY: If High Voltage is likely involved, Step 1 MUST be safety isolation.
3. STEPS: Generate 3-5 logical, actionable steps.
4. Be specific to the vehicle and symptom described.
"""

            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Symptom: {symptom}"),
            ])

            chain = prompt | self.llm_structured

            result = cast(DiagnosisResponse, chain.invoke({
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
        NEW: Uses the tool-bound LLM to find live info.
        """
        if not self.llm_researcher:
            return "No external research available."

        research_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a technical researcher. Search for specific technical service bulletins (TSBs), manuals, recalls, or common forum fixes for this vehicle issue."),
            ("human", f"Vehicle: {vehicle_desc}\nIssue: {symptom}")
        ])

        # We invoke the researcher. Note: In a real agent loop, this would need
        # an AgentExecutor to actually *execute* the tool call and feed it back.
        # For simplicity in this snippet, we assume a direct query or use a 
        # simple invoke if you are using a model that handles the search internally 
        # or use LangGraph for the execution loop. 

        # SIMPLIFIED approach for immediate use (Single Shot):
        # We just run the search tool directly to get context string
        try:
             # Direct tool use is often faster for simple context injection
            query = f"{vehicle_desc} {symptom} common problems diagnostic steps"
            search_results = self.search_tool.invoke(query)
            return search_results
        except Exception as e:
            logger.warning(f"Research failed: {e}")
            return "Search unavailable."

