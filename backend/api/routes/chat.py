from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

from models.user import User
from models.chat_history import ChatHistory, ChatMessage, MessageRole, ConversationContext
from api.routes.auth import get_current_user
from core.ml_models import get_ml_models

router = APIRouter()

# Request/Response models
class ChatMessageRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatMessageResponse(BaseModel):
    message: str
    response: str
    session_id: str
    timestamp: datetime
    requires_medical_attention: bool = False
    emergency_detected: bool = False

class ChatSessionResponse(BaseModel):
    session_id: str
    messages: List[dict]
    context: dict
    session_start: datetime
    is_active: bool
    requires_medical_attention: bool
    emergency_detected: bool

def detect_emergency_keywords(message: str) -> bool:
    """Detect emergency situations from user messages"""
    emergency_keywords = [
        "heart attack", "chest pain", "can't breathe", "stroke", "unconscious",
        "severe pain", "bleeding heavily", "overdose", "suicide", "emergency"
    ]
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in emergency_keywords)

def detect_medical_attention_needed(message: str) -> bool:
    """Detect if medical attention might be needed"""
    medical_keywords = [
        "severe", "persistent", "worsening", "blood", "fever", "dizzy",
        "vomiting", "difficult", "painful", "swollen", "doctor", "hospital"
    ]
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in medical_keywords)

def generate_health_response(message: str, ml_models) -> str:
    """Generate contextual health response"""
    # Try to use AI model first
    try:
        if ml_models:
            response = ml_models.generate_chat_response(message)
            if response and len(response.strip()) > 10:
                return response
    except Exception:
        pass
    
    # Fallback to rule-based responses
    message_lower = message.lower()
    
    # Emergency responses
    if detect_emergency_keywords(message):
        return ("I'm concerned about what you're describing. This sounds like it could be a medical emergency. "
                "Please call emergency services (911) immediately or go to the nearest emergency room. "
                "Don't wait for an appointment.")
    
    # Symptom responses
    if any(word in message_lower for word in ["headache", "head pain"]):
        return ("Headaches can have various causes. If it's severe, sudden, or accompanied by fever, "
                "vision changes, or neck stiffness, please seek medical attention. Otherwise, try "
                "staying hydrated, resting in a quiet room, and consider over-the-counter pain relief.")
    
    if any(word in message_lower for word in ["fever", "temperature"]):
        return ("A fever can be a sign that your body is fighting an infection. Monitor your temperature, "
                "stay hydrated, and rest. If your fever is above 103°F (39.4°C) or persists for more than "
                "3 days, please consult a healthcare provider.")
    
    if any(word in message_lower for word in ["cough", "coughing"]):
        return ("Coughs can be caused by various factors including infections, allergies, or irritants. "
                "Stay hydrated, consider honey for throat soothing, and avoid irritants. If the cough "
                "persists for more than 2 weeks or is accompanied by blood, fever, or difficulty breathing, "
                "please see a doctor.")
    
    # General health questions
    if any(word in message_lower for word in ["diet", "nutrition", "food"]):
        return ("A balanced diet includes plenty of fruits, vegetables, whole grains, lean proteins, "
                "and healthy fats. Try to limit processed foods, excessive sugar, and saturated fats. "
                "Stay hydrated and consider consulting a nutritionist for personalized advice.")
    
    if any(word in message_lower for word in ["exercise", "workout", "fitness"]):
        return ("Regular exercise is great for your health! Aim for at least 150 minutes of moderate "
                "aerobic activity per week, plus strength training twice a week. Start slowly if you're "
                "new to exercise and consult your doctor before starting any new fitness program.")
    
    if any(word in message_lower for word in ["sleep", "tired", "fatigue"]):
        return ("Good sleep is crucial for health. Aim for 7-9 hours per night. Maintain a regular "
                "sleep schedule, create a comfortable sleep environment, and avoid screens before bed. "
                "If you continue to feel tired despite adequate sleep, consider consulting a healthcare provider.")
    
    # Default response
    return ("I understand your health concern. While I can provide general health information, "
            "I recommend consulting with a healthcare professional for personalized medical advice. "
            "Is there a specific aspect of your health you'd like to know more about?")

@router.post("/send", response_model=ChatMessageResponse)
async def send_message(
    chat_request: ChatMessageRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        # Get or create session
        session_id = chat_request.session_id or str(uuid.uuid4())
        
        chat_history = await ChatHistory.find_one({
            "user_id": current_user.id,
            "session_id": session_id,
            "is_active": True
        })
        
        if not chat_history:
            chat_history = ChatHistory(
                user_id=current_user.id,
                session_id=session_id
            )
            await chat_history.insert()
        
        # Detect emergency and medical attention flags
        emergency_detected = detect_emergency_keywords(chat_request.message)
        medical_attention = detect_medical_attention_needed(chat_request.message)
        
        # Update flags
        if emergency_detected:
            chat_history.emergency_detected = True
        if medical_attention:
            chat_history.requires_medical_attention = True
        
        # Add user message
        chat_history.add_message(MessageRole.USER, chat_request.message)
        
        # Generate response
        ml_models = get_ml_models()
        response = generate_health_response(chat_request.message, ml_models)
        
        # Add assistant response
        chat_history.add_message(MessageRole.ASSISTANT, response)
        
        # Update context based on message content
        message_lower = chat_request.message.lower()
        if any(symptom in message_lower for symptom in ["pain", "ache", "hurt", "sore"]):
            if "pain" not in chat_history.context.symptoms_discussed:
                chat_history.context.symptoms_discussed.append("pain")
        
        await chat_history.save()
        
        return ChatMessageResponse(
            message=chat_request.message,
            response=response,
            session_id=session_id,
            timestamp=datetime.utcnow(),
            requires_medical_attention=chat_history.requires_medical_attention,
            emergency_detected=chat_history.emergency_detected
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat service error: {str(e)}"
        )

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(current_user: User = Depends(get_current_user)):
    chat_sessions = await ChatHistory.find(
        {"user_id": current_user.id}
    ).sort(-ChatHistory.session_start).limit(10).to_list()
    
    return [
        ChatSessionResponse(
            session_id=session.session_id,
            messages=[msg.dict() for msg in session.messages],
            context=session.context.dict(),
            session_start=session.session_start,
            is_active=session.is_active,
            requires_medical_attention=session.requires_medical_attention,
            emergency_detected=session.emergency_detected
        )
        for session in chat_sessions
    ]

@router.get("/session/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    chat_session = await ChatHistory.find_one({
        "user_id": current_user.id,
        "session_id": session_id
    })
    
    if not chat_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    return ChatSessionResponse(
        session_id=chat_session.session_id,
        messages=[msg.dict() for msg in chat_session.messages],
        context=chat_session.context.dict(),
        session_start=chat_session.session_start,
        is_active=chat_session.is_active,
        requires_medical_attention=chat_session.requires_medical_attention,
        emergency_detected=chat_session.emergency_detected
    )

@router.post("/session/{session_id}/end")
async def end_chat_session(
    session_id: str,
    current_user: User = Depends(get_current_user)
):
    chat_session = await ChatHistory.find_one({
        "user_id": current_user.id,
        "session_id": session_id,
        "is_active": True
    })
    
    if not chat_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active chat session not found"
        )
    
    chat_session.end_session()
    await chat_session.save()
    
    return {"message": "Chat session ended successfully"}

@router.post("/session/{session_id}/feedback")
async def submit_feedback(
    session_id: str,
    rating: int,
    current_user: User = Depends(get_current_user)
):
    if not 1 <= rating <= 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Rating must be between 1 and 5"
        )
    
    chat_session = await ChatHistory.find_one({
        "user_id": current_user.id,
        "session_id": session_id
    })
    
    if not chat_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    chat_session.user_satisfaction = rating
    await chat_session.save()
    
    return {"message": "Feedback submitted successfully"}
