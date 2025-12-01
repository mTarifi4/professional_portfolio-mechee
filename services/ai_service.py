import os
import logging
from typing import Dict, Any

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from schemas import DiagnosisResponse

logger = logging.getLogger(__name__)


class AIService:
    """
    Pure AI logic for generating diagnostic checklists.
    No database calls - focuses solely on LLM interaction.
    """
    
    def __init__(self):
        self.llm_structured = None
        self._initialize()

    def _initialize(self):
        """Initialize the LLM with structured output."""
        openai_key = os.environ.get("OPENAI_API_KEY")

        if not openai_key:
            logger.warning("OPENAI_API_KEY missing. AI Service disabled, using fallback.")
            return

        try:
            base_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
            self.llm_structured = base_llm.with_structured_output(DiagnosisResponse)
            logger.info("AIService initialized successfully.")
        except Exception as e:
            logger.error(f"AIService initialization failed: {e}")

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

        try:
            system_prompt = """You are an expert EV Diagnostic Technician.
Create a diagnostic checklist for: {vehicle}.

CONVERSATION HISTORY:
{history}

INSTRUCTIONS:
1. Rely on your general knowledge of this vehicle model to suggest specific steps.
2. SAFETY: If High Voltage is likely involved, Step 1 MUST be safety isolation.
3. STEPS: Generate 3-5 logical, actionable steps.
4. IMAGES: Use 'battery_diagram.svg' (HV/Battery), 'fuse_diagram.svg' (Wiring), or null.
5. Be specific to the vehicle and symptom described.
"""

            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Symptom: {symptom}"),
            ])

            chain = prompt | self.llm_structured

            result: DiagnosisResponse = chain.invoke({
                "vehicle": vehicle_desc,
                "history": history_str,
                "symptom": symptom
            })

            return {
                "title": result.title,
                "steps": [step.model_dump() for step in result.steps]
            }

        except Exception as e:
            logger.error(f"AI Diagnosis Error: {e}")
            return self._get_fallback_diagnosis(vehicle_desc, symptom)
