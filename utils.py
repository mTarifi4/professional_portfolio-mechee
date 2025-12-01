import os
import logging
from langchain_openai import ChatOpenAI

from schemas import DiagnosisResponse
from services.vehicle_service import VehicleService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


llm_structured = None
llm_initialized = False


def initialize_llm():
    """Lazy loader for LLM - only initializes if API key is present"""
    global llm_structured, llm_initialized
    
    if llm_initialized:
        return
    
    llm_initialized = True
    
    openai_key = os.environ.get("OPENAI_API_KEY")
    
    if not openai_key:
        logger.info("OPENAI_API_KEY not configured - using fallback diagnostics")
        return
    
    try:        
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        llm_structured = llm.with_structured_output(DiagnosisResponse)
        logger.info("OpenAI LLM initialized successfully")
            
    except Exception as e:
        logger.error(f"LLM initialization failed: {e}")
        llm_structured = None


def get_chat_history(session_id, db, ChatHistory, limit=4):
    """Retrieve recent chat history from PostgreSQL for a session"""
    try:
        messages = ChatHistory.query.filter_by(session_id=session_id)\
            .order_by(ChatHistory.created_at.desc())\
            .limit(limit)\
            .all()
        messages = list(reversed(messages))
        return messages
    except Exception as e:
        logger.warning(f"Failed to retrieve chat history: {e}")
        return []


def save_chat_message(session_id, role, message, db, ChatHistory):
    """Save a chat message to PostgreSQL"""
    try:
        chat_entry = ChatHistory(
            session_id=session_id,
            role=role,
            message=message
        )
        db.session.add(chat_entry)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        logger.warning(f"Failed to save chat message: {e}")


def clear_session_history(session_id, db, ChatHistory):
    """Clear chat history for a session (called on new browser session)"""
    try:
        ChatHistory.query.filter_by(session_id=session_id).delete()
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        logger.warning(f"Failed to clear session history: {e}")


def get_fallback_diagnosis(vehicle_description):
    """
    Single generic fallback diagnosis when AI is unavailable.
    """
    return {
        "title": f"General Diagnostic Procedure - {vehicle_description}",
        "steps": [
            {
                "order": 1,
                "action": "Perform Safety Isolation",
                "detail": "Disconnect 12V negative terminal. Verify HV system lockout before proceeding.",
                "image_ref": "battery_diagram.svg"
            },
            {
                "order": 2,
                "action": "Scan for Diagnostic Trouble Codes",
                "detail": "Connect OBDII/manufacturer-specific scanner to read current and stored faults.",
                "image_ref": None
            },
            {
                "order": 3,
                "action": "Visual Inspection",
                "detail": "Inspect relevant components for physical damage, loose connections, or wear.",
                "image_ref": "fuse_diagram.svg"
            },
            {
                "order": 4,
                "action": "Document Findings",
                "detail": "Record all fault codes and observations for further diagnosis.",
                "image_ref": None
            }
        ]
    }


def get_diagnosis(vin, symptom, db=None, VinCache=None, provided_vehicle_info=None, 
                  session_id="default", ChatHistory=None):
    """
    Generate a diagnostic checklist based on VIN and symptom.
    Uses AI (OpenAI) when available, falls back to generic response otherwise.
    
    Args:
        vin: Vehicle Identification Number
        symptom: Description of the issue
        db: Database session
        VinCache: VIN cache model
        provided_vehicle_info: Pre-provided vehicle data (from saved vehicles or manual entry)
        session_id: Browser session ID for chat history
        ChatHistory: ChatHistory model for conversation persistence
    """
    initialize_llm()
    
    vehicle_info = provided_vehicle_info
    vehicle_description = "Electric Vehicle"
    
    if not vehicle_info and db and VinCache and vin:
        vehicle_service = VehicleService(db, VinCache)
        vehicle_info = vehicle_service.lookup_vin(vin)
    
    if vehicle_info and vehicle_info.get('make'):
        vehicle_description = f"{vehicle_info.get('year', '')} {vehicle_info.get('make', '')} {vehicle_info.get('model', '')}".strip()
    
    if llm_structured and symptom:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            
            history_summary = "No previous history."
            if db and ChatHistory and session_id:
                chat_messages = get_chat_history(session_id, db, ChatHistory)
                if chat_messages:
                    history_summary = "\n".join([
                        f"{msg.role}: {msg.message}" for msg in chat_messages
                    ])
            
            system_prompt = """You are an expert EV Diagnostic Technician.
Create a diagnostic checklist for: {vehicle}.

CONVERSATION HISTORY:
{history_summary}

RULES:
1. SAFETY: If High Voltage is involved, Step 1 MUST be safety isolation.
2. STEPS: Generate between 3 and 5 logical, actionable steps.
3. IMAGES: Use 'battery_diagram.svg' for battery/HV issues, 'fuse_diagram.svg' for wiring/fuse issues, or null for other steps.
4. Be specific to the vehicle and symptom described.
"""
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Symptom: {symptom}"),
            ])
            
            chain = prompt | llm_structured
            
            response = chain.invoke({
                "vehicle": vehicle_description,
                "history_summary": history_summary,
                "symptom": symptom
            })
            
            if db and ChatHistory and session_id:
                save_chat_message(session_id, "user", symptom, db, ChatHistory)
                save_chat_message(session_id, "assistant", f"Diagnosis: {response.title}", db, ChatHistory)
            
            return {
                "title": response.title,
                "vehicle_info": vehicle_info,
                "steps": [step.model_dump() for step in response.steps]
            }
            
        except Exception as e:
            logger.error(f"AI diagnosis failed: {e}")
    
    fallback = get_fallback_diagnosis(vehicle_description)
    fallback["vehicle_info"] = vehicle_info
    return fallback
