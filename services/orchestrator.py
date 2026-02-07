import logging
from typing import Dict, Any, Optional, Union

from services.cases.tesla_y_cases import get_static_case

logger = logging.getLogger(__name__)


class DiagnosisOrchestrator:
    """
    Coordinates the diagnosis workflow across services.
    Implements the "Case Router" pattern to switch between 
    static SOPs and Generative AI.
    """

    def __init__(self, vehicle_service, chat_service, ai_service, youtube_service=None, language_service=None):
        self.vehicle_service = vehicle_service
        self.chat_service = chat_service
        self.ai_service = ai_service
        self.youtube_service = youtube_service
        self.language_service = language_service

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
        vehicle_desc = self._build_vehicle_description(vehicle_data)

        detected_lang = "en"
        english_symptom = symptom

        if self.language_service:
            detected_lang = self.language_service.detect_language(symptom)
            if detected_lang == "ar":
                logger.info(f"Arabic input detected. Translating symptom to English.")
                english_symptom = self.language_service.translate_to_english(symptom)
                logger.info(f"Translated symptom: {english_symptom}")

        diagnosis_result = None

        is_tesla_y = "TESLA" in vehicle_desc.upper() and "MODEL Y" in vehicle_desc.upper()

        if is_tesla_y:
            case_id = self.ai_service.route_symptom(vehicle_desc, english_symptom)
            if case_id and case_id != "none":
                logger.info(f"Router Hit! Using static case: {case_id}")
                diagnosis_result = get_static_case(case_id)

        if not diagnosis_result:
            logger.info("Router Miss. Generating AI diagnosis.")
            history_text = self.chat_service.get_history_as_text(session_id)
            diagnosis_result = self.ai_service.diagnose(
                vehicle_desc=vehicle_desc,
                symptom=english_symptom,
                history_str=history_text
            )

        ai_response_summary = f"Diagnosis: {diagnosis_result.get('title')}"
        self.chat_service.save_interaction(session_id, english_symptom, ai_response_summary)

        videos = []
        if self.youtube_service:
            try:
                videos = self.youtube_service.search_videos(vehicle_desc, english_symptom)
            except Exception as e:
                logger.error(f"YouTube video search failed: {e}")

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

        if detected_lang == "ar" and self.language_service:
            logger.info("Translating diagnosis result to Arabic.")
            translated = self.language_service.translate_diagnosis_to_arabic(result)
            if translated is not None:
                result = translated
            else:
                detected_lang = "en"

        result["language"] = detected_lang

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