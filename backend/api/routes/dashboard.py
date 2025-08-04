from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime, timedelta
from bson import ObjectId

from models.user import User
from models.prediction import Prediction, PredictionType, RiskLevel
from models.health_record import HealthRecord
from api.routes.auth import get_current_user

router = APIRouter()

# Response models
class DashboardStats(BaseModel):
    total_predictions: int
    high_risk_predictions: int
    recent_predictions: int
    health_score: float

class RiskDistribution(BaseModel):
    low: int
    moderate: int
    high: int
    critical: int

class PredictionTrend(BaseModel):
    date: str
    count: int
    risk_score: float

class DashboardResponse(BaseModel):
    stats: DashboardStats
    risk_distribution: RiskDistribution
    prediction_trends: List[PredictionTrend]
    recent_predictions: List[Dict[str, Any]]
    health_insights: List[str]

@router.get("/overview", response_model=DashboardResponse)
async def get_dashboard_overview(
    current_user: User = Depends(get_current_user),
    days: int = Query(default=30, le=365)
):
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get all predictions for the user
    all_predictions = await Prediction.find(
        Prediction.user_id == current_user.id
    ).to_list()
    
    # Filter recent predictions
    recent_predictions = [
        pred for pred in all_predictions 
        if pred.created_at >= start_date
    ]
    
    # Calculate stats
    total_predictions = len(all_predictions)
    high_risk_predictions = len([
        pred for pred in all_predictions 
        if pred.prediction_result.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
    ])
    recent_count = len(recent_predictions)
    
    # Calculate health score (0-100, higher is better)
    if total_predictions > 0:
        high_risk_ratio = high_risk_predictions / total_predictions
        health_score = max(0, 100 - (high_risk_ratio * 100))
    else:
        health_score = 85.0  # Default score for new users
    
    # Risk distribution
    risk_distribution = RiskDistribution(
        low=len([p for p in all_predictions if p.prediction_result.risk_level == RiskLevel.LOW]),
        moderate=len([p for p in all_predictions if p.prediction_result.risk_level == RiskLevel.MODERATE]),
        high=len([p for p in all_predictions if p.prediction_result.risk_level == RiskLevel.HIGH]),
        critical=len([p for p in all_predictions if p.prediction_result.risk_level == RiskLevel.CRITICAL])
    )
    
    # Prediction trends (group by day)
    trends_dict = {}
    for pred in recent_predictions:
        date_key = pred.created_at.strftime("%Y-%m-%d")
        if date_key not in trends_dict:
            trends_dict[date_key] = {"count": 0, "risk_scores": []}
        trends_dict[date_key]["count"] += 1
        trends_dict[date_key]["risk_scores"].append(pred.overall_risk_score)
    
    prediction_trends = []
    for date_key, data in sorted(trends_dict.items()):
        avg_risk = sum(data["risk_scores"]) / len(data["risk_scores"]) if data["risk_scores"] else 0
        prediction_trends.append(PredictionTrend(
            date=date_key,
            count=data["count"],
            risk_score=avg_risk
        ))
    
    # Recent predictions summary
    recent_pred_summary = []
    for pred in sorted(all_predictions, key=lambda x: x.created_at, reverse=True)[:5]:
        recent_pred_summary.append({
            "id": str(pred.id),
            "type": pred.prediction_result.prediction_type.value,
            "risk_level": pred.prediction_result.risk_level.value,
            "date": pred.created_at.isoformat(),
            "risk_score": pred.overall_risk_score
        })
    
    # Generate health insights
    health_insights = generate_health_insights(all_predictions, current_user)
    
    return DashboardResponse(
        stats=DashboardStats(
            total_predictions=total_predictions,
            high_risk_predictions=high_risk_predictions,
            recent_predictions=recent_count,
            health_score=health_score
        ),
        risk_distribution=risk_distribution,
        prediction_trends=prediction_trends,
        recent_predictions=recent_pred_summary,
        health_insights=health_insights
    )

def generate_health_insights(predictions: List[Prediction], user: User) -> List[str]:
    """Generate personalized health insights based on predictions"""
    insights = []
    
    if not predictions:
        insights.append("Welcome! Start by taking a health assessment to get personalized insights.")
        return insights
    
    # Recent high-risk predictions
    recent_high_risk = [
        pred for pred in predictions 
        if pred.created_at >= datetime.utcnow() - timedelta(days=30)
        and pred.prediction_result.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]
    ]
    
    if recent_high_risk:
        insights.append(
            f"You have {len(recent_high_risk)} high-risk prediction(s) in the last 30 days. "
            "Consider consulting with a healthcare provider."
        )
    
    # Most common risk factors
    all_risk_factors = []
    for pred in predictions:
        all_risk_factors.extend(pred.risk_factors)
    
    if all_risk_factors:
        from collections import Counter
        common_factors = Counter(all_risk_factors).most_common(3)
        if common_factors:
            factor_names = [factor[0] for factor in common_factors]
            insights.append(
                f"Your most common risk factors are: {', '.join(factor_names)}. "
                "Focus on addressing these areas for better health outcomes."
            )
    
    # Prediction types analysis
    prediction_types = [pred.prediction_result.prediction_type for pred in predictions]
    if prediction_types:
        from collections import Counter
        type_counts = Counter(prediction_types)
        
        if PredictionType.HEART_DISEASE in type_counts and type_counts[PredictionType.HEART_DISEASE] > 2:
            insights.append(
                "You've had multiple heart disease assessments. "
                "Consider regular cardio exercise and a heart-healthy diet."
            )
        
        if PredictionType.DIABETES in type_counts and type_counts[PredictionType.DIABETES] > 2:
            insights.append(
                "You've had multiple diabetes assessments. "
                "Monitor your blood sugar and maintain a balanced diet."
            )
    
    # General encouragement
    low_risk_count = len([
        pred for pred in predictions 
        if pred.prediction_result.risk_level == RiskLevel.LOW
    ])
    
    if low_risk_count > len(predictions) * 0.7:
        insights.append(
            "Great job! Most of your assessments show low risk. "
            "Keep up the healthy lifestyle choices."
        )
    
    # Default insight if none generated
    if not insights:
        insights.append(
            "Continue monitoring your health regularly and follow the recommendations "
            "from your assessments."
        )
    
    return insights[:4]  # Limit to 4 insights

@router.get("/health-trends")
async def get_health_trends(
    current_user: User = Depends(get_current_user),
    prediction_type: str = Query(None),
    days: int = Query(default=90, le=365)
):
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Build query
    query = {"user_id": current_user.id, "created_at": {"$gte": start_date}}
    if prediction_type:
        query["prediction_result.prediction_type"] = prediction_type
    
    predictions = await Prediction.find(query).sort("created_at").to_list()
    
    # Group by week
    trends = {}
    for pred in predictions:
        week_start = pred.created_at.replace(
            hour=0, minute=0, second=0, microsecond=0
        ) - timedelta(days=pred.created_at.weekday())
        week_key = week_start.strftime("%Y-%m-%d")
        
        if week_key not in trends:
            trends[week_key] = {
                "week_start": week_key,
                "prediction_count": 0,
                "avg_risk_score": 0,
                "risk_scores": []
            }
        
        trends[week_key]["prediction_count"] += 1
        trends[week_key]["risk_scores"].append(pred.overall_risk_score)
    
    # Calculate averages
    for week_data in trends.values():
        if week_data["risk_scores"]:
            week_data["avg_risk_score"] = sum(week_data["risk_scores"]) / len(week_data["risk_scores"])
        del week_data["risk_scores"]  # Remove raw scores from response
    
    return {
        "trends": list(trends.values()),
        "total_predictions": len(predictions),
        "date_range": {
            "start": start_date.isoformat(),
            "end": end_date.isoformat()
        }
    }
