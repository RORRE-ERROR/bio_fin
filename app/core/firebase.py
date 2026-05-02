import firebase_admin
from firebase_admin import credentials, db
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

def init_firebase():
    """Initializes the Firebase Admin SDK."""
    if not firebase_admin._apps:
        try:
            if settings.FIREBASE_DATABASE_URL:
                cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred, {
                    'databaseURL': settings.FIREBASE_DATABASE_URL
                })
                logger.info("Firebase Admin SDK initialized successfully.")
            else:
                logger.warning("FIREBASE_DATABASE_URL not set. Skipping Firebase init.")
        except Exception as e:
            logger.error(f"Failed to initialize Firebase: {e}")
            raise e
