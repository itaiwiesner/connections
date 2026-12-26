from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from health.serializers import HealthResponseSerializer
from health.services import HEALTH_ERROR, HEALTH_OK, check_database


class HealthView(APIView):
    authentication_classes = []
    permission_classes = []

    @extend_schema(
        operation_id="health_retrieve",
        summary="Health check",
        description="Checks that the API can reach the database.",
        responses={200: HealthResponseSerializer, 503: HealthResponseSerializer},
        tags=["health"],
    )
    def get(self, request: Request) -> Response:
        database_status = check_database()
        payload = {
            "status": HEALTH_OK if database_status == HEALTH_OK else HEALTH_ERROR,
            "database": database_status,
        }
        serializer = HealthResponseSerializer(payload)
        http_status = (
            status.HTTP_200_OK
            if database_status == HEALTH_OK
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )
        return Response(serializer.data, status=http_status)
