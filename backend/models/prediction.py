from beanie import Document
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from bson import ObjectId
from enum import Enum

class PredictionType(str, Enum):
    HEART_DISEASE = "heart_disease"
    DIABETES = "diabetes"
    ANEMIA = "anemia"
    GENERAL_HEALTH = "general_health"

class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"

class PredictionResult(BaseModel):
    prediction_type: PredictionType
    prediction_value: int  # 0 or 1 for binary classification
    probability_scores: Dict[str, float]
    risk_level: RiskLevel
    confidence_score: float
    
class Recommendation(BaseModel):
    category: str  # lifestyle, medical, diet, exercise
    title: str
    description: str
    priority: str  # high, medium, low
    urgency: str  # immediate, soon, routine

class Prediction(Document):
    user_id: ObjectId = Field(index=True)
    health_record_id: ObjectId = Field(index=True)
    
    # Prediction details
    prediction_result: PredictionResult
    recommendations: List[Recommendation] = []
    
    # Input features used for prediction
    input_features: Dict[str, Any] = {}
    model_version: str = "1.0"
    
    # Risk assessment
    overall_risk_score: float = Field(ge=0, le=1)
    risk_factors: List[str] = []
    
    # Follow-up
    follow_up_required: bool = False
    follow_up_date: Optional[datetime] = None
    follow_up_notes: Optional[str] = None
    
    # Doctor review
    doctor_reviewed: bool = False
    doctor_id: Optional[ObjectId] = None
    doctor_notes: Optional[str] = None
    doctor_reviewed_at: Optional[datetime] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        collection = "predictions"
        indexes = [
            "user_id",
            "prediction_result.prediction_type",
            "prediction_result.risk_level",
            "created_at"
        ]
        
    def __str__(self):
        return f"Prediction(user_id={self.user_id}, type={self.prediction_result.prediction_type})"
