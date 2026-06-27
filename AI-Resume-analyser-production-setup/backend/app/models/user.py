from app.database.mongodb import get_db


def users_collection():
    return get_db().users
