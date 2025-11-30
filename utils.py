import os
import logging
from typing import List, Optional, Literal
import requests

from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ValidImage = Literal["battery_diagram.svg", "fuse_diagram.svg", None]


class DiagnosticStep(BaseModel):
    order: int = Field(description="The sequential step number")
    action: str = Field(description="Action title (e.g., 'Check Voltage')")
    detail: str = Field(description="Precise technical instruction")
    image_ref: Optional[ValidImage] = Field(
        description="Select 'battery_diagram.svg' for HV/Battery issues, 'fuse_diagram.svg' for wiring, else null",
        default=None
    )


class DiagnosisResponse(BaseModel):
    title: str = Field(description="A professional title for the diagnosis")
    steps: List[DiagnosticStep]


llm_structured = None
vectorstore = None
rag_initialized = False


def initialize_rag():
    """Lazy loader for RAG components - only initializes if API keys are present"""
    global llm_structured, vectorstore, rag_initialized
    
    if rag_initialized:
        return
    
    rag_initialized = True
    
    openai_key = os.environ.get("OPENAI_API_KEY")
    pinecone_key = os.environ.get("PINECONE_API_KEY")
    
    if not openai_key:
        logger.info("OPENAI_API_KEY not configured - using fallback diagnostics")
        return
    
    try:
        from langchain_openai import ChatOpenAI, OpenAIEmbeddings
        from langchain_pinecone import PineconeVectorStore
        
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        llm_structured = llm.with_structured_output(DiagnosisResponse)
        logger.info("OpenAI LLM initialized successfully")
        
        if pinecone_key:
            try:
                index_name = os.environ.get("PINECONE_INDEX", "ev-maintenance-rag")
                embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
                vectorstore = PineconeVectorStore(
                    index_name=index_name,
                    embedding=embeddings
                )
                logger.info(f"Pinecone vectorstore initialized: {index_name}")
            except Exception as e:
                logger.warning(f"Pinecone initialization failed (optional): {e}")
                vectorstore = None
        else:
            logger.info("PINECONE_API_KEY not configured - RAG disabled, using direct LLM")
            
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


def lookup_vin_from_api(vin):
    """
    Queries the NHTSA API to decode a VIN.
    Returns a dictionary of vehicle attributes or None if failed.
    """
    base_url = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues"
    
    try:
        response = requests.get(f"{base_url}/{vin}", params={'format': 'json'}, timeout=10)
        response.raise_for_status()
        
        data = response.json()

        if data.get('Results'):
            vehicle_data = data['Results'][0]
            
            make = vehicle_data.get('Make')
            if not make:
                return None
            
            return {
                'vin': vin,
                'year': vehicle_data.get('ModelYear'),
                'make': make,
                'model': vehicle_data.get('Model'),
                'manufacturer': vehicle_data.get('Manufacturer'),
                'vehicle_type': vehicle_data.get('VehicleType'),
            }
        return None

    except requests.exceptions.RequestException as e:
        logger.warning(f"NHTSA API request failed: {e}")
        return None


def lookup_vin(vin, db, VinCache):
    """
    Look up VIN with caching. Checks database cache first, 
    then calls NHTSA API if not found.
    Returns vehicle data dict or None.
    """
    if len(vin) != 17:
        return None
    
    vin = vin.upper()
    
    cached = VinCache.query.get(vin)
    if cached:
        logger.info(f"VIN cache hit: {vin}")
        return cached.to_dict()
    
    logger.info(f"VIN cache miss, calling NHTSA API: {vin}")
    vehicle_data = lookup_vin_from_api(vin)
    
    if vehicle_data and vehicle_data.get('make'):
        cache_entry = VinCache(
            vin=vin,
            year=vehicle_data.get('year'),
            make=vehicle_data.get('make'),
            model=vehicle_data.get('model'),
            manufacturer=vehicle_data.get('manufacturer'),
            vehicle_type=vehicle_data.get('vehicle_type')
        )
        db.session.add(cache_entry)
        try:
            db.session.commit()
            logger.info(f"VIN cached: {vin}")
        except Exception as e:
            db.session.rollback()
            logger.warning(f"Failed to cache VIN: {e}")
        
        return vehicle_data
    
    return None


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
    Uses AI (OpenAI + optional Pinecone RAG) when available, 
    falls back to generic response otherwise.
    
    Args:
        vin: Vehicle Identification Number
        symptom: Description of the issue
        db: Database session
        VinCache: VIN cache model
        provided_vehicle_info: Pre-provided vehicle data (from saved vehicles or manual entry)
        session_id: Browser session ID for chat history
        ChatHistory: ChatHistory model for conversation persistence
    """
    initialize_rag()
    
    vehicle_info = provided_vehicle_info
    vehicle_description = "Electric Vehicle"
    
    if not vehicle_info and db and VinCache and vin:
        vehicle_info = lookup_vin(vin, db, VinCache)
    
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
            
            context_str = ""
            if vectorstore:
                try:
                    retriever = vectorstore.as_retriever(
                        search_type="mmr",
                        search_kwargs={"k": 4, "lambda_mult": 0.5}
                    )
                    docs = retriever.invoke(f"{vehicle_description} {symptom}")
                    context_str = "\n\n".join([d.page_content for d in docs])
                    logger.info(f"Retrieved {len(docs)} documents from Pinecone")
                except Exception as e:
                    logger.warning(f"Pinecone retrieval failed: {e}")
                    context_str = ""
            
            system_prompt = """You are an expert EV Diagnostic Technician.
Create a diagnostic checklist for: {vehicle}.

CONVERSATION HISTORY:
{history_summary}

{context_section}

RULES:
1. SAFETY: If High Voltage is involved, Step 1 MUST be safety isolation.
2. STEPS: Generate between 3 and 5 logical, actionable steps.
3. IMAGES: Use 'battery_diagram.svg' for battery/HV issues, 'fuse_diagram.svg' for wiring/fuse issues, or null for other steps.
4. Be specific to the vehicle and symptom described.
"""
            
            context_section = ""
            if context_str:
                context_section = f"REFERENCE DOCUMENTATION:\n{context_str}"
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Symptom: {symptom}"),
            ])
            
            chain = prompt | llm_structured
            
            response = chain.invoke({
                "vehicle": vehicle_description,
                "history_summary": history_summary,
                "context_section": context_section,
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
