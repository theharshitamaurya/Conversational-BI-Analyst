# database/__init__.py
from .mongo_client import mongo_client, MongoDBClient

__all__ = ['mongo_client', 'MongoDBClient']
