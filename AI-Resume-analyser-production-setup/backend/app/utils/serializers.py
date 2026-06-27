from datetime import datetime
from bson import ObjectId


def serialize_doc(value):
    if isinstance(value, list):
        return [serialize_doc(item) for item in value]
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key == "_id":
                result["id"] = str(item)
            elif key.endswith("_id") and isinstance(item, ObjectId):
                result[key] = str(item)
            else:
                result[key] = serialize_doc(item)
        return result
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    return value
