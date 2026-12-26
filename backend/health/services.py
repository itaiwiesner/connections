from django.db import connections
from django.db.utils import OperationalError

HEALTH_OK = "ok"
HEALTH_ERROR = "error"


def check_database() -> str:
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
    except OperationalError:
        return HEALTH_ERROR
    return HEALTH_OK
