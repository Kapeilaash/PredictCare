from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from models.user import User
from models.health_record import HealthRecord, VitalSigns, LabResults, LifestyleData, Symptoms
from models.prediction import Prediction, PredictionResult, PredictionType, RiskLevel, Recommendation
from api.routes.auth import get_current_user
from core.ml_models import get_ml_models

router = APIRouter()

# Request models
class HeartDiseaseInput(BaseModel):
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
    created_at: datetime

def generate_heart_disease_recommendations(risk_level: RiskLevel, risk_factors: List[str]) -> List[Recommendation]:
    """Generate recommendations based on heart disease prediction"""
    recommendations = []
    
    if risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
        recommendations.extend([
            Recommendation(
                category="medical",
                title="Consult Cardiologist",
                description="Schedule an appointment with a cardiologist for comprehensive evaluation",
                priority="high",
                urgency="immediate"
            ),
            Recommendation(
                category="lifestyle",
                title="Emergency Action Plan",
                description="Have emergency contacts ready and know symptoms of heart attack",
                priority="high",
                urgency="immediate"
            )
        ])
    
    recommendations.extend([
        Recommendation(
            category="diet",
            title="Heart-Healthy Diet",
            description="Follow a Mediterranean diet rich in fruits, vegetables, and omega-3 fatty acids",
            priority="high",
            urgency="soon"
        ),
        Recommendation(
            category="exercise",
            title="Regular Cardio Exercise",
            description="Engage in 150 minutes of moderate-intensity aerobic activity per week",
            priority="medium",
            urgency="routine"
        ),
        Recommendation(
            category="lifestyle",
            title="Stress Management",
            description="Practice stress reduction techniques like meditation or yoga",
            priority="medium",
            urgency="routine"
        )
    ])
    
    return recommendations

def generate_diabetes_recommendations(risk_level: RiskLevel, risk_factors: List[str]) -> List[Recommendation]:
    """Generate recommendations based on diabetes prediction"""
    recommendations = []
    
    if risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
        recommendations.extend([
            Recommendation(
                category="medical",
                title="Diabetes Screening",
                description="Get HbA1c and fasting glucose tests done immediately",
                priority="high",
                urgency="immediate"
            ),
            Recommendation(
                category="medical",
                title="Endocrinologist Consultation",
                description="Schedule appointment with diabetes specialist",
                priority="high",
                urgency="soon"
            )
        ])
    
    recommendations.extend([
        Recommendation(
            category="diet",
            title="Low Glycemic Diet",
            description="Focus on foods with low glycemic index and controlled carbohydrate intake",
            priority="high",
            urgency="soon"
        ),
        Recommendation(
            category="exercise",
            title="Regular Physical Activity",
            description="Aim for 30 minutes of moderate exercise daily",
            priority="high",
            urgency="routine"
        ),
        Recommendation(
            category="lifestyle",
            title="Weight Management",
            description="Maintain healthy weight through diet and exercise",
            priority="medium",
            urgency="routine"
        )
    ])
    
    return recommendations

@router.post("/heart-disease", response_model=PredictionResponse)
async def predict_heart_disease(
    input_data: HeartDiseaseInput,
    current_user: User = Depends(get_current_user)
):
    try:
        ml_models = get_ml_models()
        
        # Convert input to feature array
        features = [
            input_data.age, input_data.sex, input_data.chest_pain_type,
            input_data.resting_blood_pressure, input_data.cholesterol,
            input_data.fasting_blood_sugar, input_data.resting_ecg,
            input_data.max_heart_rate, input_data.exercise_angina,
            input_data.st_depression, input_data.st_slope,
            input_data.vessels_colored, input_data.thalassemia
        ]
        
        # Get prediction
        result = ml_models.predict_heart_disease(features)
        
        # Determine risk level
        if result['probability']['high_risk'] >= 0.8:
            risk_level = RiskLevel.CRITICAL
        elif result['probability']['high_risk'] >= 0.6:
            risk_level = RiskLevel.HIGH
        elif result['probability']['high_risk'] >= 0.4:
            risk_level = RiskLevel.MODERATE
        else:
            risk_level = RiskLevel.LOW
        
        # Generate risk factors and recommendations
        risk_factors = []
        if input_data.cholesterol > 240:
            risk_factors.append("High cholesterol")
        if input_data.resting_blood_pressure > 140:
            risk_factors.append("High blood pressure")
        if input_data.age > 55:
            risk_factors.append("Age factor")
        if input_data.exercise_angina == 1:
            risk_factors.append("Exercise-induced angina")
        
        recommendations = generate_heart_disease_recommendations(risk_level, risk_factors)
        
        # Create prediction record
        prediction_result = PredictionResult(
            prediction_type=PredictionType.HEART_DISEASE,
            prediction_value=result['prediction'],
            probability_scores=result['probability'],
            risk_level=risk_level,
            confidence_score=max(result['probability'].values())
        )
        
        prediction = Prediction(
            user_id=current_user.id,
            health_record_id=ObjectId(),  # This should link to actual health record
            prediction_result=prediction_result,
            recommendations=recommendations,
            input_features=input_data.dict(),
            overall_risk_score=result['probability']['high_risk'],
            risk_factors=risk_factors
        )
        
        await prediction.insert()
        
        return PredictionResponse(
            id=str(prediction.id),
            prediction_type=prediction_result.prediction_type.value,
            prediction_value=prediction_result.prediction_value,
            probability_scores=prediction_result.probability_scores,
            risk_level=prediction_result.risk_level.value,
            confidence_score=prediction_result.confidence_score,
            recommendations=[rec.dict() for rec in recommendations],
            overall_risk_score=prediction.overall_risk_score,
            risk_factors=prediction.risk_factors,
            created_at=prediction.created_at
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )

@router.post("/diabetes", response_model=PredictionResponse)
async def predict_diabetes(
    input_data: DiabetesInput,
    current_user: User = Depends(get_current_user)
):
    try:
        ml_models = get_ml_models()
        
        # Convert input to feature array
        features = [
            input_data.pregnancies, input_data.glucose, input_data.blood_pressure,
            input_data.skin_thickness, input_data.insulin, input_data.bmi,
            input_data.diabetes_pedigree, input_data.age
        ]
        
        # Get prediction
        result = ml_models.predict_diabetes(features)
        
        # Determine risk level
        if result['probability']['high_risk'] >= 0.8:
            risk_level = RiskLevel.CRITICAL
        elif result['probability']['high_risk'] >= 0.6:
            risk_level = RiskLevel.HIGH
        elif result['probability']['high_risk'] >= 0.4:
            risk_level = RiskLevel.MODERATE
        else:
            risk_level = RiskLevel.LOW
        
        # Generate risk factors and recommendations
        risk_factors = []
        if input_data.glucose > 125:
            risk_factors.append("High glucose levels")
        if input_data.bmi > 30:
            risk_factors.append("Obesity")
        if input_data.age > 45:
            risk_factors.append("Age factor")
        if input_data.diabetes_pedigree > 0.5:
            risk_factors.append("Family history")
        
        recommendations = generate_diabetes_recommendations(risk_level, risk_factors)
        
        # Create prediction record
        prediction_result = PredictionResult(
            prediction_type=PredictionType.DIABETES,
            prediction_value=result['prediction'],
            probability_scores=result['probability'],
            risk_level=risk_level,
            confidence_score=max(result['probability'].values())
        )
        
        prediction = Prediction(
            user_id=current_user.id,
            health_record_id=ObjectId(),  # This should link to actual health record
            prediction_result=prediction_result,
            recommendations=recommendations,
            input_features=input_data.dict(),
            overall_risk_score=result['probability']['high_risk'],
            risk_factors=risk_factors
        )
        
        await prediction.insert()
        
        return PredictionResponse(
            id=str(prediction.id),
            prediction_type=prediction_result.prediction_type.value,
            prediction_value=prediction_result.prediction_value,
            probability_scores=prediction_result.probability_scores,
            risk_level=prediction_result.risk_level.value,
            confidence_score=prediction_result.confidence_score,
            recommendations=[rec.dict() for rec in recommendations],
            overall_risk_score=prediction.overall_risk_score,
            risk_factors=prediction.risk_factors,
            created_at=prediction.created_at
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )

@router.get("/history", response_model=List[PredictionResponse])
async def get_prediction_history(
    current_user: User = Depends(get_current_user),
    limit: int = Query(default=10, le=50),
    skip: int = Query(default=0, ge=0)
):
    predictions = await Prediction.find(
        Prediction.user_id == current_user.id
    ).sort(-Prediction.created_at).skip(skip).limit(limit).to_list()
    
    return [
        PredictionResponse(
            id=str(pred.id),
            prediction_type=pred.prediction_result.prediction_type.value,
            prediction_value=pred.prediction_result.prediction_value,
            probability_scores=pred.prediction_result.probability_scores,
            risk_level=pred.prediction_result.risk_level.value,
            confidence_score=pred.prediction_result.confidence_score,
            recommendations=[rec.dict() for rec in pred.recommendations],
            overall_risk_score=pred.overall_risk_score,
            risk_factors=pred.risk_factors,
            created_at=pred.created_at
        )
        for pred in predictions
    ]
