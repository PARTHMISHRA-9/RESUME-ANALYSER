from app.database.mongodb import get_db


def resumes_collection():
    return get_db().resumes
