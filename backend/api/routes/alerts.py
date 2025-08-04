from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from models.user import User
from models.prediction import Prediction, RiskLevel
from api.routes.auth import get_current_user
from core.config import settings

router = APIRouter()

# Request/Response models
class AlertPreferences(BaseModel):
    email_alerts: bool = True
    sms_alerts: bool = False
    high_risk_notifications: bool = True
    weekly_summaries: bool = True
    reminder_frequency: str = "weekly"  # daily, weekly, monthly

class AlertResponse(BaseModel):
    id: str
    user_id: str
    alert_type: str
    message: str
    sent_at: datetime
    delivery_method: str
    status: str

# In-memory alert storage (in production, use database)
alerts_store = []

async def send_email_alert(email: str, subject: str, message: str):
    """Send email alert (placeholder implementation)"""
    # In production, implement actual email sending using FastAPI-Mail
    print(f"EMAIL ALERT to {email}: {subject} - {message}")
    return True

async def send_sms_alert(phone: str, message: str):
    """Send SMS alert (placeholder implementation)"""
    # In production, implement actual SMS sending using Twilio
    print(f"SMS ALERT to {phone}: {message}")
    return True

def create_alert_message(prediction: Prediction) -> str:
    """Create alert message based on prediction"""
    risk_level = prediction.prediction_result.risk_level
    prediction_type = prediction.prediction_result.prediction_type.value
    
    if risk_level == RiskLevel.CRITICAL:
        return (
            f"🚨 URGENT: Your {prediction_type} assessment shows CRITICAL risk. "
            f"Please seek immediate medical attention."
        )
    elif risk_level == RiskLevel.HIGH:
        return (
            f"⚠️ HIGH RISK: Your {prediction_type} assessment shows high risk. "
            f"Please consult with a healthcare provider soon."
        )
    elif risk_level == RiskLevel.MODERATE:
        return (
            f"⚡ MODERATE RISK: Your {prediction_type} assessment shows moderate risk. "
            f"Consider lifestyle changes and monitor your health."
        )
    else:
        return (
            f"✅ LOW RISK: Your {prediction_type} assessment shows low risk. "
            f"Keep up the good work with your health management!"
        )

@router.post("/send-risk-alert")
async def send_risk_alert(
    background_tasks: BackgroundTasks,
    prediction_id: str,
    current_user: User = Depends(get_current_user)
):
    """Send risk alert for a specific prediction"""
    try:
        prediction = await Prediction.get(ObjectId(prediction_id))
        if not prediction or prediction.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prediction not found"
            )
        
        # Create alert message
        message = create_alert_message(prediction)
        
        # Get user alert preferences (placeholder - in production, store in database)
        email_alerts = True  # Default preference
        sms_alerts = False   # Default preference
        
        alerts_sent = []
        
        # Send email alert
        if email_alerts and current_user.email:
            background_tasks.add_task(
                send_email_alert,
                current_user.email,
                f"Health Alert - {prediction.prediction_result.prediction_type.value}",
                message
            )
            
            alert_record = {
                "id": str(ObjectId()),
                "user_id": str(current_user.id),
                "alert_type": "risk_assessment",
                "message": message,
                "sent_at": datetime.utcnow(),
                "delivery_method": "email",
                "status": "sent"
            }
            alerts_store.append(alert_record)
            alerts_sent.append(alert_record)
        
        # Send SMS alert
        if sms_alerts and current_user.profile and current_user.profile.phone:
            background_tasks.add_task(
                send_sms_alert,
                current_user.profile.phone,
                message
            )
            
            alert_record = {
                "id": str(ObjectId()),
                "user_id": str(current_user.id),
                "alert_type": "risk_assessment",
                "message": message,
                "sent_at": datetime.utcnow(),
                "delivery_method": "sms",
                "status": "sent"
            }
            alerts_store.append(alert_record)
            alerts_sent.append(alert_record)
        
        return {
            "message": "Risk alerts sent successfully",
            "alerts_sent": len(alerts_sent),
            "prediction_id": prediction_id
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send alert: {str(e)}"
        )

@router.post("/schedule-reminder")
async def schedule_health_reminder(
    reminder_date: datetime,
    message: str,
    current_user: User = Depends(get_current_user)
):
    """Schedule a health reminder"""
    # In production, use a task queue like Celery
    reminder_record = {
        "id": str(ObjectId()),
        "user_id": str(current_user.id),
        "alert_type": "reminder",
        "message": message,
        "scheduled_for": reminder_date,
        "status": "scheduled"
    }
    
    alerts_store.append(reminder_record)
    
    return {
        "message": "Health reminder scheduled successfully",
        "reminder_id": reminder_record["id"],
        "scheduled_for": reminder_date
    }

@router.get("/history", response_model=List[AlertResponse])
async def get_alert_history(
    current_user: User = Depends(get_current_user),
    limit: int = 20
):
    """Get user's alert history"""
    user_alerts = [
        alert for alert in alerts_store 
        if alert["user_id"] == str(current_user.id)
    ]
    
    # Sort by sent_at descending
    user_alerts.sort(key=lambda x: x.get("sent_at", datetime.min), reverse=True)
    
    return [
        AlertResponse(
            id=alert["id"],
            user_id=alert["user_id"],
            alert_type=alert["alert_type"],
            message=alert["message"],
            sent_at=alert.get("sent_at", datetime.utcnow()),
            delivery_method=alert.get("delivery_method", "email"),
            status=alert["status"]
        )
        for alert in user_alerts[:limit]
    ]

@router.post("/preferences")
async def update_alert_preferences(
    preferences: AlertPreferences,
    current_user: User = Depends(get_current_user)
):
    """Update user's alert preferences"""
    # In production, store preferences in database
    # For now, just return success
    return {
        "message": "Alert preferences updated successfully",
        "preferences": preferences.dict()
    }

@router.get("/preferences", response_model=AlertPreferences)
async def get_alert_preferences(current_user: User = Depends(get_current_user)):
    """Get user's alert preferences"""
    # In production, retrieve from database
    # For now, return default preferences
    return AlertPreferences()

@router.post("/emergency-contact")
async def notify_emergency_contact(
    background_tasks: BackgroundTasks,
    message: str,
    current_user: User = Depends(get_current_user)
):
    """Notify emergency contact in case of critical health situation"""
    if not current_user.profile or not current_user.profile.emergency_contact:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No emergency contact configured"
        )
    
    emergency_message = (
        f"HEALTH EMERGENCY ALERT: {current_user.profile.first_name} "
        f"{current_user.profile.last_name} may need medical attention. "
        f"Message: {message}"
    )
    
    # Send email to emergency contact
    background_tasks.add_task(
        send_email_alert,
        current_user.profile.emergency_contact,
        "Emergency Health Alert",
        emergency_message
    )
    
    alert_record = {
        "id": str(ObjectId()),
        "user_id": str(current_user.id),
        "alert_type": "emergency",
        "message": emergency_message,
        "sent_at": datetime.utcnow(),
        "delivery_method": "email",
        "status": "sent"
    }
    alerts_store.append(alert_record)
    
    return {
        "message": "Emergency contact notified successfully",
        "emergency_contact": current_user.profile.emergency_contact
    }
