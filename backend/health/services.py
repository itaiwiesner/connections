from django.db import DatabaseError, connections

HEALTH_OK = "ok"
HEALTH_ERROR = "error"


def check_database() -> str:
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError:
        return HEALTH_ERROR
    return HEALTH_OK
