from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from models.user import User
from models.health_record import HealthRecord
from models.prediction import Prediction
from models.chat_history import ChatHistory
from core.config import settings
import logging

logger = logging.getLogger(__name__)

class Database:
    client: AsyncIOMotorClient = None
    database = None

db = Database()

async def get_database() -> AsyncIOMotorClient:
    return db.database

async def init_db():
    """Initialize database connection and beanie models"""
    try:
        # Create Motor client
        db.client = AsyncIOMotorClient(settings.MONGODB_URL)
        db.database = db.client[settings.DATABASE_NAME]
        
        # Initialize beanie with document models
        await init_beanie(
            database=db.database,
            document_models=[
                User,
                HealthRecord,
                Prediction,
                ChatHistory
            ]
        )
        
        logger.info("Database initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise

async def close_db():
    """Close database connection"""
    if db.client:
        db.client.close()
        logger.info("Database connection closed")
