from beanie import Document
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from bson import ObjectId

class VitalSigns(BaseModel):
    blood_pressure_systolic: Optional[float] = None
    blood_pressure_diastolic: Optional[float] = None
    heart_rate: Optional[float] = None
    body_temperature: Optional[float] = None
    respiratory_rate: Optional[float] = None
    oxygen_saturation: Optional[float] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    bmi: Optional[float] = None

class LabResults(BaseModel):
    glucose: Optional[float] = None
    cholesterol_total: Optional[float] = None
    cholesterol_hdl: Optional[float] = None
    cholesterol_ldl: Optional[float] = None
    triglycerides: Optional[float] = None
    hemoglobin: Optional[float] = None
    white_blood_cells: Optional[float] = None
    red_blood_cells: Optional[float] = None
    platelets: Optional[float] = None
    creatinine: Optional[float] = None
    urea: Optional[float] = None
    
class LifestyleData(BaseModel):
    smoking_status: Optional[str] = None  # never, former, current
    alcohol_consumption: Optional[str] = None  # none, light, moderate, heavy
    exercise_frequency: Optional[str] = None  # daily, weekly, monthly, rarely
    sleep_hours: Optional[float] = None
    stress_level: Optional[int] = Field(None, ge=1, le=10)  # 1-10 scale
    diet_type: Optional[str] = None

class Symptoms(BaseModel):
    primary_symptoms: List[str] = []
    secondary_symptoms: List[str] = []
    symptom_duration: Optional[str] = None
    symptom_severity: Optional[int] = Field(None, ge=1, le=10)  # 1-10 scale
    pain_location: Optional[str] = None

class HealthRecord(Document):
    user_id: ObjectId = Field(index=True)
    record_date: datetime = Field(default_factory=datetime.utcnow)
    
    # Health data sections
    vital_signs: Optional[VitalSigns] = None
    lab_results: Optional[LabResults] = None
    lifestyle_data: Optional[LifestyleData] = None
    symptoms: Optional[Symptoms] = None
    
    # Additional data
    notes: Optional[str] = None
    attachments: Optional[List[str]] = []  # File URLs/paths
    doctor_notes: Optional[str] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[ObjectId] = None  # User or doctor who created
    
    class Settings:
        collection = "health_records"
        
    def __str__(self):
        return f"HealthRecord(user_id={self.user_id}, date={self.record_date})"
