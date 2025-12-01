import logging
from typing import Dict, Any, Optional, Union

logger = logging.getLogger(__name__)


class DiagnosisOrchestrator:
    """
    Coordinates the diagnosis workflow across services.
    Prepares for future multi-agent architecture (LangGraph, state machines).
    """
    
    def __init__(self, vehicle_service, chat_service, ai_service):
        """
        Initialize with atomic service dependencies.
        
        Args:
            vehicle_service: VehicleService instance for VIN/vehicle lookups
            chat_service: ChatService instance for conversation history
            ai_service: AIService instance for AI diagnosis generation
        """
        self.vehicle_service = vehicle_service
        self.chat_service = chat_service
        self.ai_service = ai_service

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
        
        This is where future enhancements will live:
        - "If simple -> use gpt-4o-mini"
        - "If complex -> use gpt-4-turbo + tools"
        """
        vehicle_desc = self._build_vehicle_description(vehicle_data)
        
        history_text = self.chat_service.get_history_as_text(session_id)
        
        diagnosis_result = self.ai_service.diagnose(
            vehicle_desc=vehicle_desc,
            symptom=symptom,
            history_str=history_text
        )
        
        ai_response_summary = f"Diagnosis: {diagnosis_result.get('title')}"
        self.chat_service.save_interaction(session_id, symptom, ai_response_summary)
        
        return {
            "vehicle_info": vehicle_data,
            "title": diagnosis_result.get("title"),
            "steps": diagnosis_result.get("steps", [])
        }

    def run_with_vin(self, vin: str, symptom: str, session_id: str) -> Dict[str, Any]:
        """
        Execute diagnosis workflow with VIN lookup.
        
        Args:
            vin: 17-character VIN to decode
            symptom: User's description of the issue
            session_id: Browser session ID for chat history
            
        Returns:
            Dict with vehicle_info, title, and steps
        """
        logger.info(f"Running diagnosis with VIN: {vin[:4]}...")
        
        vehicle_data = self.vehicle_service.lookup_vin(vin)
        
        return self._execute_diagnosis(vehicle_data, symptom, session_id)

    def run_with_saved_vehicle(self, vehicle_id: str, user_id: str, symptom: str, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Execute diagnosis workflow with a saved vehicle.
        
        Args:
            vehicle_id: UUID of the saved vehicle
            user_id: UUID of the user (for ownership verification)
            symptom: User's description of the issue
            session_id: Browser session ID for chat history
            
        Returns:
            Dict with vehicle_info, title, and steps, or None if vehicle not found/unauthorized
        """
        logger.info(f"Running diagnosis with saved vehicle: {vehicle_id} for user: {user_id}")
        
        vehicle_data = self.vehicle_service.get_saved_vehicle(vehicle_id, user_id)
        
        if vehicle_data is None:
            return None
        
        return self._execute_diagnosis(vehicle_data, symptom, session_id)

    def run_with_manual_entry(self, vehicle_dict: Dict[str, str], symptom: str, session_id: str) -> Dict[str, Any]:
        """
        Execute diagnosis workflow with manually entered vehicle info.
        
        Args:
            vehicle_dict: Dict with 'make', 'model', 'year' keys (optionally 'vin')
            symptom: User's description of the issue
            session_id: Browser session ID for chat history
            
        Returns:
            Dict with vehicle_info, title, and steps
        """
        logger.info(f"Running diagnosis with manual entry: {vehicle_dict.get('make')} {vehicle_dict.get('model')}")
        
        vehicle_data = {
            'vin': vehicle_dict.get('vin'),
            'year': vehicle_dict.get('year'),
            'make': vehicle_dict.get('make'),
            'model': vehicle_dict.get('model'),
        }
        
        return self._execute_diagnosis(vehicle_data, symptom, session_id)
