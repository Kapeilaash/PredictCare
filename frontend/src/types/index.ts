// User types
export interface User {
  id: string;
  email: string;
  username: string;
  role: 'patient' | 'doctor' | 'admin';
  profile?: UserProfile;
  is_active: boolean;
  created_at: string;
}

export interface UserProfile {
  first_name: string;
  last_name: string;
  date_of_birth?: string;
  gender?: string;
  phone?: string;
  emergency_contact?: string;
  medical_history?: string[];
  allergies?: string[];
  current_medications?: string[];
}

// Authentication types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  username: string;
  password: string;
  role?: 'patient' | 'doctor' | 'admin';
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

// Prediction types
export interface PredictionResult {
  id: string;
  prediction_type: string;
  prediction_value: number;
  probability_scores: {
    low_risk: number;
    high_risk: number;
  };
  risk_level: 'low' | 'moderate' | 'high' | 'critical';
  confidence_score: number;
  recommendations: Recommendation[];
  overall_risk_score: number;
  risk_factors: string[];
  created_at: string;
}

export interface Recommendation {
  category: string;
  title: string;
  description: string;
  priority: 'high' | 'medium' | 'low';
  urgency: 'immediate' | 'soon' | 'routine';
}

// Health data types
export interface HeartDiseaseInput {
  age: number;
  sex: number;
  chest_pain_type: number;
  resting_blood_pressure: number;
  cholesterol: number;
  fasting_blood_sugar: number;
  resting_ecg: number;
  max_heart_rate: number;
  exercise_angina: number;
  st_depression: number;
  st_slope: number;
  vessels_colored: number;
  thalassemia: number;
}

export interface DiabetesInput {
  pregnancies: number;
  glucose: number;
  blood_pressure: number;
  skin_thickness: number;
  insulin: number;
  bmi: number;
  diabetes_pedigree: number;
  age: number;
}

// Chat types
export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  metadata?: any;
}

export interface ChatSession {
  session_id: string;
  messages: ChatMessage[];
  context: any;
  session_start: string;
  is_active: boolean;
  requires_medical_attention: boolean;
  emergency_detected: boolean;
}

export interface ChatRequest {
  message: string;
  session_id?: string;
}

export interface ChatResponse {
  message: string;
  response: string;
  session_id: string;
  timestamp: string;
  requires_medical_attention: boolean;
  emergency_detected: boolean;
}

// Dashboard types
export interface DashboardStats {
  total_predictions: number;
  high_risk_predictions: number;
  recent_predictions: number;
  health_score: number;
}

export interface RiskDistribution {
  low: number;
  moderate: number;
  high: number;
  critical: number;
}

export interface PredictionTrend {
  date: string;
  count: number;
  risk_score: number;
}

export interface DashboardData {
  stats: DashboardStats;
  risk_distribution: RiskDistribution;
  prediction_trends: PredictionTrend[];
  recent_predictions: any[];
  health_insights: string[];
}

// Alert types
export interface Alert {
  id: string;
  user_id: string;
  alert_type: string;
  message: string;
  sent_at: string;
  delivery_method: string;
  status: string;
}

export interface AlertPreferences {
  email_alerts: boolean;
  sms_alerts: boolean;
  high_risk_notifications: boolean;
  weekly_summaries: boolean;
  reminder_frequency: 'daily' | 'weekly' | 'monthly';
}
