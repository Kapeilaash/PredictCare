import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, List
import logging
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from core.config import settings

logger = logging.getLogger(__name__)

class MLModels:
    """Singleton class to manage ML models"""
    _instance = None
    _models = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def load_models(self):
        """Load all ML models"""
        try:
            model_dir = Path(settings.MODEL_DIR)
            model_dir.mkdir(exist_ok=True)
            
            # Load disease prediction models
            await self._load_disease_models(model_dir)
            
            # Load chatbot model
            await self._load_chatbot_model()
            
            logger.info("All ML models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading ML models: {e}")
            raise
    
    async def _load_disease_models(self, model_dir: Path):
        """Load disease prediction models"""
        # Heart Disease Model
        heart_model_path = model_dir / settings.HEART_DISEASE_MODEL
        if heart_model_path.exists():
            self._models['heart_disease'] = joblib.load(heart_model_path)
            logger.info("Heart disease model loaded")
        else:
            logger.warning("Heart disease model not found, will create default")
            self._models['heart_disease'] = self._create_default_heart_model()
        
        # Diabetes Model
        diabetes_model_path = model_dir / settings.DIABETES_MODEL
        if diabetes_model_path.exists():
            self._models['diabetes'] = joblib.load(diabetes_model_path)
            logger.info("Diabetes model loaded")
        else:
            logger.warning("Diabetes model not found, will create default")
            self._models['diabetes'] = self._create_default_diabetes_model()
    
    async def _load_chatbot_model(self):
        """Load chatbot model"""
        try:
            self._models['chatbot_tokenizer'] = AutoTokenizer.from_pretrained(
                settings.CHATBOT_MODEL
            )
            self._models['chatbot_model'] = AutoModelForCausalLM.from_pretrained(
                settings.CHATBOT_MODEL
            )
            logger.info("Chatbot model loaded")
        except Exception as e:
            logger.warning(f"Could not load chatbot model: {e}")
            self._models['chatbot_tokenizer'] = None
            self._models['chatbot_model'] = None
    
    def _create_default_heart_model(self):
        """Create a default heart disease model for demo purposes"""
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.model_selection import train_test_split
        
        # This is a placeholder - in production, you'd train on real data
        # Generate some dummy data for demonstration
        np.random.seed(42)
        X = np.random.rand(1000, 13)  # 13 features typical for heart disease
        y = np.random.randint(0, 2, 1000)  # Binary classification
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Save the model
        model_path = Path(settings.MODEL_DIR) / settings.HEART_DISEASE_MODEL
        joblib.dump(model, model_path)
        
        return model
    
    def _create_default_diabetes_model(self):
        """Create a default diabetes model for demo purposes"""
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.model_selection import train_test_split
        
        # This is a placeholder - in production, you'd train on real data
        np.random.seed(42)
        X = np.random.rand(1000, 8)  # 8 features typical for diabetes
        y = np.random.randint(0, 2, 1000)  # Binary classification
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Save the model
        model_path = Path(settings.MODEL_DIR) / settings.DIABETES_MODEL
        joblib.dump(model, model_path)
        
        return model
    
    def get_model(self, model_name: str):
        """Get a loaded model"""
        return self._models.get(model_name)
    
    def predict_heart_disease(self, features: List[float]) -> Dict[str, Any]:
        """Predict heart disease risk"""
        model = self.get_model('heart_disease')
        if model is None:
            raise ValueError("Heart disease model not loaded")
        
        features_array = np.array(features).reshape(1, -1)
        prediction = model.predict(features_array)[0]
        probability = model.predict_proba(features_array)[0]
        
        return {
            'prediction': int(prediction),
            'probability': {
                'low_risk': float(probability[0]),
                'high_risk': float(probability[1])
            },
            'risk_level': 'High' if prediction == 1 else 'Low'
        }
    
    def predict_diabetes(self, features: List[float]) -> Dict[str, Any]:
        """Predict diabetes risk"""
        model = self.get_model('diabetes')
        if model is None:
            raise ValueError("Diabetes model not loaded")
        
        features_array = np.array(features).reshape(1, -1)
        prediction = model.predict(features_array)[0]
        probability = model.predict_proba(features_array)[0]
        
        return {
            'prediction': int(prediction),
            'probability': {
                'low_risk': float(probability[0]),
                'high_risk': float(probability[1])
            },
            'risk_level': 'High' if prediction == 1 else 'Low'
        }
    
    def generate_chat_response(self, message: str, chat_history: List[str] = None) -> str:
        """Generate chatbot response"""
        tokenizer = self.get_model('chatbot_tokenizer')
        model = self.get_model('chatbot_model')
        
        if tokenizer is None or model is None:
            return "I'm sorry, the chatbot is currently unavailable. Please try again later."
        
        try:
            # Prepare input
            if chat_history:
                context = " ".join(chat_history[-5:])  # Last 5 messages for context
                input_text = f"{context} {message}"
            else:
                input_text = message
            
            # Tokenize
            inputs = tokenizer.encode(input_text, return_tensors='pt')
            
            # Generate response
            with torch.no_grad():
                outputs = model.generate(
                    inputs,
                    max_length=inputs.shape[1] + 50,
                    num_return_sequences=1,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id
                )
            
            # Decode response
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract only the new part
            if len(response) > len(input_text):
                response = response[len(input_text):].strip()
            
            return response if response else "I understand your concern. Could you please provide more details?"
            
        except Exception as e:
            logger.error(f"Error generating chat response: {e}")
            return "I'm sorry, I'm having trouble processing your request right now."

# Global instance
ml_models = MLModels()

async def load_models():
    """Load all ML models"""
    await ml_models.load_models()

def get_ml_models() -> MLModels:
    """Get ML models instance"""
    return ml_models
