from app.database.mongodb import get_db


def analyses_collection():
    return get_db().analyses
