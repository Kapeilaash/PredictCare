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

# Configuration
class Settings:
    ALLOWED_HOSTS = ["http://localhost:3000", "http://127.0.0.1:3000", "*"]
    SECRET_KEY = "healthcare-secret-key-change-in-production"
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

settings = Settings()
security = HTTPBearer(auto_error=False)

# In-memory storage (replace with database in production)
users_db = {}
predictions_db = []
chat_sessions_db = {}
alerts_db = []

# Pydantic Models
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    role: str = "patient"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    role: str
    is_active: bool = True

class HeartDiseaseInput(BaseModel):
    age: int
    sex: int
    chest_pain_type: int
    resting_blood_pressure: float
    cholesterol: float
    fasting_blood_sugar: int
    resting_ecg: int
    max_heart_rate: float
    exercise_angina: int
    st_depression: float
    st_slope: int
    vessels_colored: int
    thalassemia: int

class DiabetesInput(BaseModel):
    pregnancies: int
    glucose: float
    blood_pressure: float
    skin_thickness: float
    insulin: float
    bmi: float
    diabetes_pedigree: float
    age: int

class PredictionResponse(BaseModel):
    id: str
    prediction_type: str
    prediction_value: int
    probability_scores: dict
    risk_level: str
    confidence_score: float
    recommendations: List[dict]
    overall_risk_score: float
    risk_factors: List[str]
    created_at: str

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    message: str
    response: str
    session_id: str
    timestamp: str
    requires_medical_attention: bool = False
    emergency_detected: bool = False

# Helper functions
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        payload = jwt.decode(credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id and user_id in users_db:
            return users_db[user_id]
    except jwt.PyJWTError:
        pass
    
    raise HTTPException(status_code=401, detail="Invalid authentication credentials")

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Starting Smart Healthcare Assistant API...")
    print("📊 Dashboard: http://localhost:8000/api/dashboard/overview")
    print("🔮 Predictions: http://localhost:8000/api/predictions/heart-disease") 
    print("💬 Chat: http://localhost:8000/api/chat/send")
    print("🔔 Alerts: http://localhost:8000/api/alerts/history")
    print("👤 Users: http://localhost:8000/api/users/profile")
    print("🔐 Auth: http://localhost:8000/api/auth/login")
    print("📖 Docs: http://localhost:8000/docs")
    yield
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

# Root endpoints
@app.get("/")
async def root():
    return {
        "message": "Smart Healthcare Assistant API", 
        "version": "1.0.0",
        "status": "running",
        "features": [
            "AI Disease Prediction",
            "Health Monitoring", 
            "Intelligent Chatbot",
            "Real-time Alerts",
            "Analytics Dashboard"
        ],
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "auth": "/api/auth/*",
            "users": "/api/users/*",
            "predictions": "/api/predictions/*",
            "chat": "/api/chat/*",
            "dashboard": "/api/dashboard/*",
            "alerts": "/api/alerts/*"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "timestamp": datetime.now().isoformat(),
        "service": "smart-healthcare-assistant",
        "database": "in-memory (demo mode)",
        "ml_models": "demo models loaded"
    }

# ============================================================================
# AUTHENTICATION ENDPOINTS (/api/auth/*)
# ============================================================================

@app.post("/api/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    """Register a new user"""
    # Check if user already exists
    for existing_user in users_db.values():
        if existing_user["email"] == user_data.email or existing_user["username"] == user_data.username:
            raise HTTPException(status_code=400, detail="Email or username already registered")
    
    # Create new user
    user_id = str(uuid.uuid4())
    hashed_password = hash_password(user_data.password)
    
    user = {
        "id": user_id,
        "email": user_data.email,
        "username": user_data.username,
        "hashed_password": hashed_password,
        "role": user_data.role,
        "is_active": True,
        "created_at": datetime.utcnow().isoformat()
    }
    
    users_db[user_id] = user
    
    return UserResponse(
        id=user_id,
        email=user["email"],
        username=user["username"],
        role=user["role"],
        is_active=user["is_active"]
    )

@app.post("/api/auth/login", response_model=Token)
async def login(login_data: UserLogin):
    """Login user and return access token"""
    # Find user by email
    user = None
    for u in users_db.values():
        if u["email"] == login_data.email:
            user = u
            break
    
    if not user or not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    if not user["is_active"]:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    # Create access token
    access_token = create_access_token(data={"sub": user["id"]})
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        username=current_user["username"],
        role=current_user["role"],
        is_active=current_user["is_active"]
    )

# ============================================================================
# USER MANAGEMENT ENDPOINTS (/api/users/*)
# ============================================================================

@app.get("/api/users/profile")
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    """Get user profile"""
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "username": current_user["username"],
        "role": current_user["role"],
        "profile": {
            "first_name": "John",
            "last_name": "Doe",
            "date_of_birth": "1990-01-01",
            "gender": "Male",
            "phone": "+1234567890"
        },
        "is_active": current_user["is_active"]
    }

@app.put("/api/users/profile")
async def update_user_profile(
    profile_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Update user profile"""
    # In a real app, update the database
    return {
        "message": "Profile updated successfully",
        "profile": profile_data
    }

# ============================================================================
# PREDICTION ENDPOINTS (/api/predictions/*)
# ============================================================================

@app.post("/api/predictions/heart-disease", response_model=PredictionResponse)
async def predict_heart_disease(
    input_data: HeartDiseaseInput,
    current_user: dict = Depends(get_current_user)
):
    """Predict heart disease risk"""
    # Simulate ML prediction (replace with actual model)
    import random
    
    # Simple risk calculation based on key factors
    risk_score = 0.0
    risk_factors = []
    
    if input_data.age > 50:
        risk_score += 0.2
        risk_factors.append("Age over 50")
    
    if input_data.cholesterol > 240:
        risk_score += 0.3
        risk_factors.append("High cholesterol")
        
    if input_data.resting_blood_pressure > 140:
        risk_score += 0.25
        risk_factors.append("High blood pressure")
        
    if input_data.exercise_angina == 1:
        risk_score += 0.2
        risk_factors.append("Exercise-induced angina")
    
    # Add some randomness for demo
    risk_score += random.uniform(0, 0.2)
    risk_score = min(risk_score, 1.0)
    
    # Determine risk level
    if risk_score >= 0.7:
        risk_level = "critical"
    elif risk_score >= 0.5:
        risk_level = "high"
    elif risk_score >= 0.3:
        risk_level = "moderate"
    else:
        risk_level = "low"
    
    # Generate recommendations
    recommendations = []
    if risk_level in ["high", "critical"]:
        recommendations.extend([
            {"category": "medical", "title": "Consult Cardiologist", "description": "Schedule appointment immediately"},
            {"category": "lifestyle", "title": "Reduce Salt Intake", "description": "Limit sodium to less than 2300mg daily"}
        ])
    
    recommendations.extend([
        {"category": "exercise", "title": "Regular Cardio", "description": "30 minutes moderate exercise daily"},
        {"category": "diet", "title": "Heart-Healthy Diet", "description": "Mediterranean diet with omega-3 rich foods"}
    ])
    
    prediction_id = str(uuid.uuid4())
    prediction = {
        "id": prediction_id,
        "user_id": current_user["id"],
        "prediction_type": "heart_disease",
        "prediction_value": 1 if risk_score > 0.5 else 0,
        "probability_scores": {
            "low_risk": 1 - risk_score,
            "high_risk": risk_score
        },
        "risk_level": risk_level,
        "confidence_score": 0.85,
        "recommendations": recommendations,
        "overall_risk_score": risk_score,
        "risk_factors": risk_factors,
        "created_at": datetime.utcnow().isoformat(),
        "input_data": input_data.dict()
    }
    
    predictions_db.append(prediction)
    
    return PredictionResponse(**prediction)

@app.post("/api/predictions/diabetes", response_model=PredictionResponse)
async def predict_diabetes(
    input_data: DiabetesInput,
    current_user: dict = Depends(get_current_user)
):
    """Predict diabetes risk"""
    import random
    
    # Simple risk calculation
    risk_score = 0.0
    risk_factors = []
    
    if input_data.glucose > 125:
        risk_score += 0.4
        risk_factors.append("High glucose levels")
    
    if input_data.bmi > 30:
        risk_score += 0.25
        risk_factors.append("Obesity (BMI > 30)")
        
    if input_data.age > 45:
        risk_score += 0.15
        risk_factors.append("Age over 45")
        
    if input_data.diabetes_pedigree > 0.5:
        risk_score += 0.2
        risk_factors.append("Family history of diabetes")
    
    risk_score += random.uniform(0, 0.15)
    risk_score = min(risk_score, 1.0)
    
    # Determine risk level
    if risk_score >= 0.7:
        risk_level = "critical"
    elif risk_score >= 0.5:
        risk_level = "high"
    elif risk_score >= 0.3:
        risk_level = "moderate"
    else:
        risk_level = "low"
    
    recommendations = []
    if risk_level in ["high", "critical"]:
        recommendations.extend([
            {"category": "medical", "title": "Diabetes Screening", "description": "Get HbA1c test immediately"},
            {"category": "medical", "title": "Endocrinologist Consultation", "description": "See diabetes specialist"}
        ])
    
    recommendations.extend([
        {"category": "diet", "title": "Low Glycemic Diet", "description": "Focus on low glycemic index foods"},
        {"category": "exercise", "title": "Regular Activity", "description": "30 minutes daily exercise"}
    ])
    
    prediction_id = str(uuid.uuid4())
    prediction = {
        "id": prediction_id,
        "user_id": current_user["id"],
        "prediction_type": "diabetes",
        "prediction_value": 1 if risk_score > 0.5 else 0,
        "probability_scores": {
            "low_risk": 1 - risk_score,
            "high_risk": risk_score
        },
        "risk_level": risk_level,
        "confidence_score": 0.82,
        "recommendations": recommendations,
        "overall_risk_score": risk_score,
        "risk_factors": risk_factors,
        "created_at": datetime.utcnow().isoformat(),
        "input_data": input_data.dict()
    }
    
    predictions_db.append(prediction)
    
    return PredictionResponse(**prediction)

@app.get("/api/predictions/history")
async def get_prediction_history(
    current_user: dict = Depends(get_current_user),
    limit: int = 10,
    skip: int = 0
):
    """Get user's prediction history"""
    user_predictions = [
        p for p in predictions_db 
        if p["user_id"] == current_user["id"]
    ]
    
    # Sort by created_at descending
    user_predictions.sort(key=lambda x: x["created_at"], reverse=True)
    
    return user_predictions[skip:skip+limit]

# ============================================================================
# CHAT ENDPOINTS (/api/chat/*)
# ============================================================================

@app.post("/api/chat/send", response_model=ChatResponse)
async def send_chat_message(
    chat_request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """Send message to health chatbot"""
    session_id = chat_request.session_id or str(uuid.uuid4())
    
    # Simple chatbot responses (replace with actual NLP model)
    message_lower = chat_request.message.lower()
    
    # Emergency detection
    emergency_keywords = ["chest pain", "heart attack", "can't breathe", "stroke", "emergency"]
    emergency_detected = any(keyword in message_lower for keyword in emergency_keywords)
    
    medical_attention_keywords = ["severe", "blood", "fever", "dizzy", "vomiting"]
    requires_medical_attention = any(keyword in message_lower for keyword in medical_attention_keywords)
    
    # Generate response
    if emergency_detected:
        response = "🚨 This sounds like a medical emergency! Please call 911 immediately or go to the nearest emergency room. Don't wait for an appointment."
    elif "headache" in message_lower:
        response = "Headaches can have various causes. If it's severe, sudden, or accompanied by fever, vision changes, or neck stiffness, please seek medical attention. Otherwise, try staying hydrated, resting in a quiet room, and consider over-the-counter pain relief."
    elif "fever" in message_lower:
        response = "A fever can be a sign that your body is fighting an infection. Monitor your temperature, stay hydrated, and rest. If your fever is above 103°F (39.4°C) or persists for more than 3 days, please consult a healthcare provider."
    elif any(word in message_lower for word in ["diet", "nutrition", "food"]):
        response = "A balanced diet includes plenty of fruits, vegetables, whole grains, lean proteins, and healthy fats. Try to limit processed foods, excessive sugar, and saturated fats. Stay hydrated and consider consulting a nutritionist for personalized advice."
    elif any(word in message_lower for word in ["exercise", "workout", "fitness"]):
        response = "Regular exercise is great for your health! Aim for at least 150 minutes of moderate aerobic activity per week, plus strength training twice a week. Start slowly if you're new to exercise and consult your doctor before starting any new fitness program."
    else:
        response = "I understand your health concern. While I can provide general health information, I recommend consulting with a healthcare professional for personalized medical advice. Is there a specific aspect of your health you'd like to know more about?"
    
    # Store chat session
    if session_id not in chat_sessions_db:
        chat_sessions_db[session_id] = {
            "session_id": session_id,
            "user_id": current_user["id"],
            "messages": [],
            "created_at": datetime.utcnow().isoformat(),
            "emergency_detected": False,
            "requires_medical_attention": False
        }
    
    # Add messages to session
    chat_sessions_db[session_id]["messages"].extend([
        {
            "role": "user",
            "content": chat_request.message,
            "timestamp": datetime.utcnow().isoformat()
        },
        {
            "role": "assistant", 
            "content": response,
            "timestamp": datetime.utcnow().isoformat()
        }
    ])
    
    # Update flags
    if emergency_detected:
        chat_sessions_db[session_id]["emergency_detected"] = True
    if requires_medical_attention:
        chat_sessions_db[session_id]["requires_medical_attention"] = True
    
    return ChatResponse(
        message=chat_request.message,
        response=response,
        session_id=session_id,
        timestamp=datetime.utcnow().isoformat(),
        requires_medical_attention=requires_medical_attention,
        emergency_detected=emergency_detected
    )

@app.get("/api/chat/sessions")
async def get_chat_sessions(current_user: dict = Depends(get_current_user)):
    """Get user's chat sessions"""
    user_sessions = [
        session for session in chat_sessions_db.values()
        if session["user_id"] == current_user["id"]
    ]
    return user_sessions

@app.get("/api/chat/session/{session_id}")
async def get_chat_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get specific chat session"""
    if session_id not in chat_sessions_db:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    session = chat_sessions_db[session_id]
    if session["user_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return session

# ============================================================================
# DASHBOARD ENDPOINTS (/api/dashboard/*)
# ============================================================================

@app.get("/api/dashboard/overview")
async def get_dashboard_overview(
    current_user: dict = Depends(get_current_user),
    days: int = 30
):
    """Get dashboard overview with health statistics"""
    # Get user's predictions
    user_predictions = [
        p for p in predictions_db 
        if p["user_id"] == current_user["id"]
    ]
    
    # Calculate stats
    total_predictions = len(user_predictions)
    high_risk_predictions = len([
        p for p in user_predictions 
        if p["risk_level"] in ["high", "critical"]
    ])
    
    # Calculate health score (0-100, higher is better)
    if total_predictions > 0:
        high_risk_ratio = high_risk_predictions / total_predictions
        health_score = max(0, 100 - (high_risk_ratio * 100))
    else:
        health_score = 85.0
    
    # Risk distribution
    risk_distribution = {
        "low": len([p for p in user_predictions if p["risk_level"] == "low"]),
        "moderate": len([p for p in user_predictions if p["risk_level"] == "moderate"]),
        "high": len([p for p in user_predictions if p["risk_level"] == "high"]),
        "critical": len([p for p in user_predictions if p["risk_level"] == "critical"])
    }
    
    # Prediction trends (mock data for demo)
    prediction_trends = [
        {"date": "2025-07-25", "count": 2, "risk_score": 0.3},
        {"date": "2025-07-26", "count": 1, "risk_score": 0.4},
        {"date": "2025-07-27", "count": 3, "risk_score": 0.2},
        {"date": "2025-07-28", "count": 1, "risk_score": 0.6},
        {"date": "2025-07-29", "count": 2, "risk_score": 0.3}
    ]
    
    # Recent predictions
    recent_predictions = user_predictions[-5:] if user_predictions else []
    
    # Health insights
    health_insights = []
    if high_risk_predictions > 0:
        health_insights.append(f"You have {high_risk_predictions} high-risk prediction(s). Consider consulting with a healthcare provider.")
    
    if total_predictions == 0:
        health_insights.append("Welcome! Start by taking a health assessment to get personalized insights.")
    elif health_score > 80:
        health_insights.append("Great job! Your health assessments show low risk. Keep up the healthy lifestyle choices.")
    
    health_insights.append("Continue monitoring your health regularly and follow the recommendations from your assessments.")
    
    return {
        "stats": {
            "total_predictions": total_predictions,
            "high_risk_predictions": high_risk_predictions,
            "recent_predictions": len([p for p in user_predictions if p["created_at"] >= (datetime.utcnow() - timedelta(days=7)).isoformat()]),
            "health_score": health_score
        },
        "risk_distribution": risk_distribution,
        "prediction_trends": prediction_trends,
        "recent_predictions": [
            {
                "id": p["id"],
                "type": p["prediction_type"],
                "risk_level": p["risk_level"],
                "date": p["created_at"],
                "risk_score": p["overall_risk_score"]
            } for p in recent_predictions
        ],
        "health_insights": health_insights[:4]
    }

@app.get("/api/dashboard/health-trends")
async def get_health_trends(
    current_user: dict = Depends(get_current_user),
    prediction_type: Optional[str] = None,
    days: int = 90
):
    """Get health trends over time"""
    # Filter predictions
    user_predictions = [
        p for p in predictions_db 
        if p["user_id"] == current_user["id"]
    ]
    
    if prediction_type:
        user_predictions = [
            p for p in user_predictions 
            if p["prediction_type"] == prediction_type
        ]
    
    # Group by week (mock implementation)
    trends = [
        {"week_start": "2025-07-01", "prediction_count": 3, "avg_risk_score": 0.4},
        {"week_start": "2025-07-08", "prediction_count": 2, "avg_risk_score": 0.3},
        {"week_start": "2025-07-15", "prediction_count": 4, "avg_risk_score": 0.5},
        {"week_start": "2025-07-22", "prediction_count": 1, "avg_risk_score": 0.2},
        {"week_start": "2025-07-29", "prediction_count": 2, "avg_risk_score": 0.3}
    ]
    
    return {
        "trends": trends,
        "total_predictions": len(user_predictions),
        "date_range": {
            "start": (datetime.utcnow() - timedelta(days=days)).isoformat(),
            "end": datetime.utcnow().isoformat()
        }
    }

# ============================================================================
# ALERT ENDPOINTS (/api/alerts/*)
# ============================================================================

@app.post("/api/alerts/send-risk-alert")
async def send_risk_alert(
    alert_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Send risk alert for a prediction"""
    prediction_id = alert_data.get("prediction_id")
    
    # Find the prediction
    prediction = None
    for p in predictions_db:
        if p["id"] == prediction_id and p["user_id"] == current_user["id"]:
            prediction = p
            break
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    # Create alert
    alert = {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "alert_type": "risk_assessment",
        "message": f"Risk alert for {prediction['prediction_type']} prediction: {prediction['risk_level']} risk detected",
        "sent_at": datetime.utcnow().isoformat(),
        "delivery_method": "email",
        "status": "sent",
        "prediction_id": prediction_id
    }
    
    alerts_db.append(alert)
    
    return {
        "message": "Risk alert sent successfully",
        "alert_id": alert["id"],
        "prediction_id": prediction_id
    }

@app.post("/api/alerts/schedule-reminder")
async def schedule_reminder(
    reminder_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Schedule a health reminder"""
    alert = {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "alert_type": "reminder",
        "message": reminder_data.get("message", "Health reminder"),
        "scheduled_for": reminder_data.get("reminder_date"),
        "status": "scheduled"
    }
    
    alerts_db.append(alert)
    
    return {
        "message": "Health reminder scheduled successfully",
        "reminder_id": alert["id"],
        "scheduled_for": alert["scheduled_for"]
    }

@app.get("/api/alerts/history")
async def get_alert_history(
    current_user: dict = Depends(get_current_user),
    limit: int = 20
):
    """Get user's alert history"""
    user_alerts = [
        alert for alert in alerts_db 
        if alert["user_id"] == current_user["id"]
    ]
    
    # Sort by sent_at/scheduled_for descending
    user_alerts.sort(
        key=lambda x: x.get("sent_at") or x.get("scheduled_for", ""), 
        reverse=True
    )
    
    return user_alerts[:limit]

@app.get("/api/alerts/preferences")
async def get_alert_preferences(current_user: dict = Depends(get_current_user)):
    """Get user's alert preferences"""
    return {
        "email_alerts": True,
        "sms_alerts": False,
        "high_risk_notifications": True,
        "weekly_summaries": True,
        "reminder_frequency": "weekly"
    }

@app.post("/api/alerts/preferences")
async def update_alert_preferences(
    preferences: dict,
    current_user: dict = Depends(get_current_user)
):
    """Update user's alert preferences"""
    return {
        "message": "Alert preferences updated successfully",
        "preferences": preferences
    }

@app.post("/api/alerts/emergency-contact")
async def notify_emergency_contact(
    emergency_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Notify emergency contact"""
    message = emergency_data.get("message", "Health emergency alert")
    
    alert = {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "alert_type": "emergency",
        "message": f"EMERGENCY: {message}",
        "sent_at": datetime.utcnow().isoformat(),
        "delivery_method": "email",
        "status": "sent"
    }
    
    alerts_db.append(alert)
    
    return {
        "message": "Emergency contact notified successfully",
        "alert_id": alert["id"]
    }

# ============================================================================
# MAIN APPLICATION
# ============================================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
