from pymongo import MongoClient, ASCENDING, DESCENDING
from app.config import Config

client = None
db = None


def init_db(app=None):
    global client, db
    client = MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=10000)
    db = client[Config.MONGODB_DB]
    create_indexes()
    return db


def get_db():
    if db is None:
        return init_db()
    return db


def create_indexes():
    database = db
    database.users.create_index([("email", ASCENDING)], unique=True)
    database.resumes.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    database.analyses.create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
    database.analyses.create_index([("resume_id", ASCENDING)])
    database.refresh_tokens.create_index([("token", ASCENDING)], unique=True)
