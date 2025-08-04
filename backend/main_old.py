from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
import uvicorn
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
import uuid
import hashlib
import jwt

# Fallback settings
class Settings:
    ALLOWED_HOSTS = ["http://localhost:3000", "http://127.0.0.1:3000", "*"]
    SECRET_KEY = "healthcare-secret-key-change-in-production"
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

settings = Settings()

# Security
security = HTTPBearer(auto_error=False)

# In-memory storage (replace with database in production)
users_db = {}
predictions_db = []
chat_sessions_db = {}
alerts_db = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Starting Smart Healthcare Assistant API...")
    print("📊 Dashboard endpoints: /api/dashboard/*")
    print("🔮 Prediction endpoints: /api/predictions/*") 
    print("💬 Chat endpoints: /api/chat/*")
    print("🔔 Alert endpoints: /api/alerts/*")
    print("👤 User endpoints: /api/users/*")
    print("🔐 Auth endpoints: /api/auth/*")
    yield
    # Shutdown
    print("Shutting down Healthcare Assistant API...")

app = FastAPI(
    title="Smart Healthcare Assistant API",
    description="AI-powered disease prediction and health monitoring platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for requests/responses
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str

class HeartDiseaseRequest(BaseModel):
    age: int
    sex: int  # 1 = male, 0 = female
    chest_pain_type: int  # 0-3
    resting_blood_pressure: float
    cholesterol: float
    fasting_blood_sugar: int  # 1 if >120 mg/dl, 0 otherwise
    resting_ecg: int  # 0-2
    max_heart_rate: float
    exercise_angina: int  # 1 = yes, 0 = no
    st_depression: float
    st_slope: int  # 0-2
    vessels_colored: int  # 0-3
    thalassemia: int  # 1-3

class DiabetesRequest(BaseModel):
    pregnancies: int
    glucose: float
    blood_pressure: float
    skin_thickness: float
    insulin: float
    bmi: float
    diabetes_pedigree: float
    age: int

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class PredictionResponse(BaseModel):
    id: str
    prediction_type: str
    prediction_value: int
    probability_scores: Dict[str, float]
    risk_level: str
    recommendations: List[str]
    created_at: str

# Basic routes
@app.get("/")
async def root():
    return {
        "message": "Smart Healthcare Assistant API", 
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "features": [
            "Disease Prediction",
            "Health Chatbot", 
            "Dashboard Analytics",
            "Health Monitoring"
        ]
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "service": "Smart Healthcare Assistant",
        "environment": "development",
        "timestamp": datetime.utcnow().isoformat()
    }

# Authentication endpoints
@app.post("/api/auth/register")
async def register(request: RegisterRequest):
    """Register a new user account"""
    return {
        "message": "User registered successfully",
        "user_id": str(uuid.uuid4()),
        "email": request.email,
        "username": request.username
    }

@app.post("/api/auth/login")
async def login(request: LoginRequest):
    """Login user and return access token"""
    return {
        "access_token": "sample_jwt_token_" + str(uuid.uuid4()),
        "token_type": "bearer",
        "expires_in": 3600,
        "user": {
            "email": request.email,
            "role": "patient"
        }
    }

@app.get("/api/auth/me")
async def get_current_user():
    """Get current user information"""
    return {
        "id": str(uuid.uuid4()),
        "email": "user@example.com",
        "username": "demo_user",
        "role": "patient",
        "is_active": True
    }

# Disease Prediction endpoints
@app.post("/api/predictions/heart-disease", response_model=PredictionResponse)
async def predict_heart_disease(request: HeartDiseaseRequest):
    """Predict heart disease risk based on health parameters"""
    # Mock prediction logic (replace with actual ML model)
    risk_score = (request.age * 0.02 + request.cholesterol * 0.001 + 
                 request.resting_blood_pressure * 0.002) / 3
    
    high_risk_prob = min(risk_score, 1.0)
    low_risk_prob = 1.0 - high_risk_prob
    
    risk_level = "high" if high_risk_prob > 0.6 else "moderate" if high_risk_prob > 0.4 else "low"
    
    recommendations = []
    if risk_level == "high":
        recommendations.extend([
            "Consult a cardiologist immediately",
            "Monitor blood pressure daily",
            "Follow a heart-healthy diet"
        ])
    elif risk_level == "moderate":
        recommendations.extend([
            "Regular exercise routine",
            "Reduce sodium intake",
            "Schedule regular check-ups"
        ])
    else:
        recommendations.extend([
            "Maintain current healthy lifestyle",
            "Regular annual check-ups"
        ])
    
    return PredictionResponse(
        id=str(uuid.uuid4()),
        prediction_type="heart_disease",
        prediction_value=1 if high_risk_prob > 0.5 else 0,
        probability_scores={
            "low_risk": low_risk_prob,
            "high_risk": high_risk_prob
        },
        risk_level=risk_level,
        recommendations=recommendations,
        created_at=datetime.utcnow().isoformat()
    )

@app.post("/api/predictions/diabetes", response_model=PredictionResponse)
async def predict_diabetes(request: DiabetesRequest):
    """Predict diabetes risk based on health parameters"""
    # Mock prediction logic (replace with actual ML model)
    risk_score = (request.glucose * 0.005 + request.bmi * 0.02 + 
                 request.age * 0.01) / 3
    
    high_risk_prob = min(risk_score / 100, 1.0)
    low_risk_prob = 1.0 - high_risk_prob
    
    risk_level = "high" if high_risk_prob > 0.6 else "moderate" if high_risk_prob > 0.4 else "low"
    
    recommendations = []
    if risk_level == "high":
        recommendations.extend([
            "Consult an endocrinologist",
            "Monitor blood glucose levels",
            "Follow a diabetic diet plan"
        ])
    elif risk_level == "moderate":
        recommendations.extend([
            "Increase physical activity",
            "Reduce sugar intake",
            "Maintain healthy weight"
        ])
    else:
        recommendations.extend([
            "Continue healthy eating habits",
            "Regular exercise routine"
        ])
    
    return PredictionResponse(
        id=str(uuid.uuid4()),
        prediction_type="diabetes",
        prediction_value=1 if high_risk_prob > 0.5 else 0,
        probability_scores={
            "low_risk": low_risk_prob,
            "high_risk": high_risk_prob
        },
        risk_level=risk_level,
        recommendations=recommendations,
        created_at=datetime.utcnow().isoformat()
    )

@app.get("/api/predictions/history")
async def get_prediction_history():
    """Get user's prediction history"""
    return {
        "predictions": [
            {
                "id": str(uuid.uuid4()),
                "type": "heart_disease",
                "risk_level": "low",
                "date": "2025-07-28T10:30:00Z"
            },
            {
                "id": str(uuid.uuid4()),
                "type": "diabetes",
                "risk_level": "moderate",
                "date": "2025-07-27T14:15:00Z"
            }
        ],
        "total": 2
    }

# Chat/Chatbot endpoints
@app.post("/api/chat/send")
async def send_chat_message(request: ChatRequest):
    """Send a message to the health chatbot"""
    # Mock chatbot response logic
    message = request.message.lower()
    
    if any(word in message for word in ["fever", "temperature"]):
        response = "I understand you're experiencing fever. Monitor your temperature and stay hydrated. If fever persists above 103°F, please consult a healthcare provider."
        emergency = False
    elif any(word in message for word in ["chest pain", "heart"]):
        response = "Chest pain can be serious. If you're experiencing severe chest pain, please call emergency services immediately. For mild discomfort, try to rest and avoid strenuous activity."
        emergency = True
    elif any(word in message for word in ["headache", "head pain"]):
        response = "For headaches, try resting in a quiet, dark room and stay hydrated. If headaches are severe or persistent, consider consulting a healthcare provider."
        emergency = False
    else:
        response = "I understand your health concern. Could you provide more specific details about your symptoms? For serious conditions, always consult with a healthcare professional."
        emergency = False
    
    session_id = request.session_id or str(uuid.uuid4())
    
    return {
        "message": request.message,
        "response": response,
        "session_id": session_id,
        "timestamp": datetime.utcnow().isoformat(),
        "requires_medical_attention": emergency,
        "emergency_detected": emergency
    }

@app.get("/api/chat/sessions")
async def get_chat_sessions():
    """Get user's chat session history"""
    return {
        "sessions": [
            {
                "session_id": str(uuid.uuid4()),
                "last_message": "How are you feeling today?",
                "created_at": "2025-07-29T09:00:00Z",
                "message_count": 5
            }
        ]
    }

# Dashboard endpoints
@app.get("/api/dashboard/overview")
async def get_dashboard_overview():
    """Get dashboard overview with health statistics"""
    return {
        "stats": {
            "total_predictions": 15,
            "high_risk_predictions": 2,
            "recent_predictions": 3,
            "health_score": 78.5
        },
        "risk_distribution": {
            "low": 8,
            "moderate": 5,
            "high": 2,
            "critical": 0
        },
        "prediction_trends": [
            {"date": "2025-07-25", "count": 2, "risk_score": 0.3},
            {"date": "2025-07-26", "count": 1, "risk_score": 0.4},
            {"date": "2025-07-27", "count": 3, "risk_score": 0.2},
            {"date": "2025-07-28", "count": 1, "risk_score": 0.5}
        ],
        "recent_predictions": [
            {"type": "heart_disease", "risk_level": "low", "date": "2025-07-28"},
            {"type": "diabetes", "risk_level": "moderate", "date": "2025-07-27"}
        ],
        "health_insights": [
            "Your recent assessments show good overall health",
            "Consider increasing physical activity",
            "Keep monitoring your blood pressure regularly"
        ]
    }

@app.get("/api/dashboard/health-trends")
async def get_health_trends():
    """Get health trends over time"""
    return {
        "trends": [
            {"week_start": "2025-07-21", "prediction_count": 2, "avg_risk_score": 0.3},
            {"week_start": "2025-07-14", "prediction_count": 3, "avg_risk_score": 0.4},
            {"week_start": "2025-07-07", "prediction_count": 1, "avg_risk_score": 0.2}
        ],
        "total_predictions": 6
    }

# User management endpoints
@app.get("/api/users/profile")
async def get_user_profile():
    """Get user profile information"""
    return {
        "id": str(uuid.uuid4()),
        "email": "user@example.com",
        "username": "demo_user",
        "role": "patient",
        "profile": {
            "first_name": "John",
            "last_name": "Doe",
            "age": 35,
            "gender": "male",
            "medical_history": ["Hypertension"],
            "allergies": ["Penicillin"],
            "current_medications": ["Lisinopril"]
        },
        "is_active": True
    }

@app.put("/api/users/profile")
async def update_user_profile(profile_data: dict):
    """Update user profile information"""
    return {
        "message": "Profile updated successfully",
        "updated_fields": list(profile_data.keys())
    }

# Alerts and notifications endpoints
@app.post("/api/alerts/send-risk-alert")
async def send_risk_alert(alert_data: dict):
    """Send risk alert notification"""
    return {
        "message": "Risk alert sent successfully",
        "alert_id": str(uuid.uuid4()),
        "sent_at": datetime.utcnow().isoformat()
    }

@app.get("/api/alerts/history")
async def get_alert_history():
    """Get user's alert history"""
    return {
        "alerts": [
            {
                "id": str(uuid.uuid4()),
                "type": "risk_assessment",
                "message": "High risk detected in recent health assessment",
                "sent_at": "2025-07-28T15:30:00Z",
                "status": "sent"
            }
        ]
    }

@app.get("/api/alerts/preferences")
async def get_alert_preferences():
    """Get user's alert preferences"""
    return {
        "email_alerts": True,
        "sms_alerts": False,
        "high_risk_notifications": True,
        "weekly_summaries": True,
        "reminder_frequency": "weekly"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
