from beanie import Document
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class ChatMessage(BaseModel):
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[dict] = {}

class ConversationContext(BaseModel):
    health_concern: Optional[str] = None
    symptoms_discussed: List[str] = []
    recommendations_given: List[str] = []
    medical_terms_explained: List[str] = []

class ChatHistory(Document):
    user_id: ObjectId = Field(index=True)
    session_id: str = Field(index=True)
    
    # Conversation data
    messages: List[ChatMessage] = []
    context: ConversationContext = ConversationContext()
    
    # Session metadata
    session_start: datetime = Field(default_factory=datetime.utcnow)
    session_end: Optional[datetime] = None
    is_active: bool = True
    
    # Analytics
    total_messages: int = 0
    user_satisfaction: Optional[int] = Field(None, ge=1, le=5)  # 1-5 rating
    
    # Medical flags
    requires_medical_attention: bool = False
    emergency_detected: bool = False
    referral_suggested: bool = False
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        collection = "chat_history"
        indexes = [
            "user_id",
            "session_id",
            "session_start",
            "requires_medical_attention"
        ]
        
    def add_message(self, role: MessageRole, content: str, metadata: dict = None):
        """Add a new message to the conversation"""
        message = ChatMessage(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.messages.append(message)
        self.total_messages += 1
        self.updated_at = datetime.utcnow()
        
    def get_recent_messages(self, limit: int = 10) -> List[ChatMessage]:
        """Get recent messages for context"""
        return self.messages[-limit:] if self.messages else []
        
    def end_session(self):
        """End the chat session"""
        self.session_end = datetime.utcnow()
        self.is_active = False
        self.updated_at = datetime.utcnow()
        
    def __str__(self):
        return f"ChatHistory(user_id={self.user_id}, session_id={self.session_id})"
