# database/mongo_client.py
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from config import Config
import logging


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MongoDBClient:
    """Singleton MongoDB client for business intelligence database"""
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoDBClient, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            try:
                self._client = MongoClient(
                    Config.MONGO_URI, 
                    serverSelectionTimeoutMS=5000,
                    connectTimeoutMS=10000,
                    socketTimeoutMS=10000
                )
                self._db = self._client[Config.MONGO_DB_NAME]
                
                # Test connection with ping
                self._client.admin.command('ping')
                logger.info(f"✅ Successfully connected to MongoDB: {Config.MONGO_DB_NAME}")
                
            except (ConnectionFailure, ServerSelectionTimeoutError) as e:
                logger.error(f"❌ Failed to connect to MongoDB: {str(e)}")
                logger.warning("⚠️ MongoDB connection failed. Some features may not work.")
                # Don't raise - allow app to start but show warnings
                self._client = None
                self._db = None
            except Exception as e:
                logger.error(f"❌ Unexpected error connecting to MongoDB: {str(e)}")
                self._client = None
                self._db = None
    
    @property
    def client(self):
        """Get MongoDB client"""
        return self._client
    
    @property
    def db(self):
        """Get database instance"""
        return self._db
    
    def is_connected(self):
        """Check if MongoDB is connected"""
        if not self._client:
            return False
        try:
            self._client.admin.command('ping')
            return True
        except:
            return False
    
    def get_collection(self, collection_name):
        """Get a specific collection"""
        if not self._db:
            raise ConnectionError("MongoDB is not connected")
        return self._db[collection_name]
    
    # def list_collections(self):
    #     """List all collections in database"""
    #     if not self._db:
    #         return []
    #     try:
    #         return self._db.list_collection_names()
    #     except:
    #         return []
    def list_collections(self):
        """List all collections in database"""
        # PyMongo 4+: Database objects cannot be used in truth tests
        # Must compare explicitly against None
        if self._db is None:
            return []
        try:
            return self._db.list_collection_names()
        except Exception:
            return []

    
    def close(self):
        """Close MongoDB connection"""
        if self._client:
            self._client.close()
            logger.info("MongoDB connection closed")


# Create global instance
mongo_client = MongoDBClient()
