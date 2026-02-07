import logging
from typing import Dict, Any, Optional, Union

# Import the static case retrieval function
from services.cases.tesla_y_cases import get_static_case

logger = logging.getLogger(__name__)


class DiagnosisOrchestrator:
    """
    Coordinates the diagnosis workflow across services.
    Implements the "Case Router" pattern to switch between 
    static SOPs and Generative AI.
    """

    def __init__(self, vehicle_service, chat_service, ai_service, youtube_service=None):
        """
        Initialize with atomic service dependencies.

        Args:
            vehicle_service: VehicleService instance for VIN/vehicle lookups
            chat_service: ChatService instance for conversation history
            ai_service: AIService instance for AI diagnosis generation
            youtube_service: YouTubeService instance for related video search
        """
        self.vehicle_service = vehicle_service
        self.chat_service = chat_service
        self.ai_service = ai_service
        self.youtube_service = youtube_service

    def _build_vehicle_description(self, vehicle_data: Optional[Dict]) -> str:
        """Build human-readable vehicle description from data."""
        if not vehicle_data or not vehicle_data.get('make'):
            return "Electric Vehicle"

        parts = [
            vehicle_data.get('year', ''),
            vehicle_data.get('make', ''),
            vehicle_data.get('model', '')
        ]
        return ' '.join(p for p in parts if p).strip() or "Electric Vehicle"

    def _execute_diagnosis(self, vehicle_data: Optional[Dict], symptom: str, session_id: str) -> Dict[str, Any]:
        """
        Common diagnosis execution logic used by all workflow methods.

        Flow:
        1. Build Description
        2. Check Case Router (Is this a known Tesla Model Y issue?)
        3. If Router Hit -> Use Static Steps
        4. If Router Miss -> Use Generative AI
        5. Save History & Return
        """
        vehicle_desc = self._build_vehicle_description(vehicle_data)

        diagnosis_result = None

        # --- STEP 1: ROUTER LOGIC (The "Fast Path") ---
        # Check if this is a Tesla Model Y
        is_tesla_y = "TESLA" in vehicle_desc.upper() and "MODEL Y" in vehicle_desc.upper()

        if is_tesla_y:
            # Ask AI: Is this a known standard case?
            # Returns 'none' or a specific ID like 'black_screen_restart'
            case_id = self.ai_service.route_symptom(vehicle_desc, symptom)

            if case_id and case_id != "none":
                logger.info(f"Router Hit! Using static case: {case_id}")
                diagnosis_result = get_static_case(case_id)

        # --- STEP 2: GENERATIVE AI (The "Slow Path") ---
        # If the router didn't find a match (or it wasn't a Model Y), generate it.
        if not diagnosis_result:
            logger.info("Router Miss. Generating AI diagnosis.")
            history_text = self.chat_service.get_history_as_text(session_id)

            diagnosis_result = self.ai_service.diagnose(
                vehicle_desc=vehicle_desc,
                symptom=symptom,
                history_str=history_text
            )

        # --- STEP 3: PERSISTENCE & FORMATTING ---
        # Save the result to chat history regardless of how it was generated
        ai_response_summary = f"Diagnosis: {diagnosis_result.get('title')}"
        self.chat_service.save_interaction(session_id, symptom, ai_response_summary)

        # --- STEP 4: YOUTUBE VIDEO SEARCH ---
        videos = []
        if self.youtube_service:
            try:
                videos = self.youtube_service.search_videos(vehicle_desc, symptom)
            except Exception as e:
                logger.error(f"YouTube video search failed: {e}")

        # Check if result has sections (static case) or flat steps (AI generated)
        if diagnosis_result.get("sections"):
            result = {
                "vehicle_info": vehicle_data,
                "title": diagnosis_result.get("title"),
                "sections": diagnosis_result.get("sections", [])
            }
        else:
            result = {
                "vehicle_info": vehicle_data,
                "title": diagnosis_result.get("title"),
                "sections": [{
                    "title": "Diagnostic Steps",
                    "steps": diagnosis_result.get("steps", [])
                }]
            }

        if videos:
            result["youtube_videos"] = videos

        return result

    def run_with_vin(self, vin: str, symptom: str, session_id: str) -> Dict[str, Any]:
        """
        Execute diagnosis workflow with VIN lookup.
        """
        logger.info(f"Running diagnosis with VIN: {vin[:4]}...")
        vehicle_data = self.vehicle_service.lookup_vin(vin)
        return self._execute_diagnosis(vehicle_data, symptom, session_id)

    def run_with_saved_vehicle(self, vehicle_id: str, user_id: str, symptom: str, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Execute diagnosis workflow with a saved vehicle.
        """
        logger.info(f"Running diagnosis with saved vehicle: {vehicle_id} for user: {user_id}")
        vehicle_data = self.vehicle_service.get_saved_vehicle(vehicle_id, user_id)

        if vehicle_data is None:
            return None

        return self._execute_diagnosis(vehicle_data, symptom, session_id)

    def run_with_manual_entry(self, vehicle_dict: Dict[str, str], symptom: str, session_id: str) -> Dict[str, Any]:
        """
        Execute diagnosis workflow with manually entered vehicle info.
        """
        logger.info(f"Running diagnosis with manual entry: {vehicle_dict.get('make')} {vehicle_dict.get('model')}")

        vehicle_data = {
            'vin': vehicle_dict.get('vin'),
            'year': vehicle_dict.get('year'),
            'make': vehicle_dict.get('make'),
            'model': vehicle_dict.get('model'),
        }

        return self._execute_diagnosis(vehicle_data, symptom, session_id)