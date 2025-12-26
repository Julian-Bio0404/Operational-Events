from django.db import IntegrityError
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.events.api.serializers import (
    EventCreateSerializer,
    EventModelSerializer,
)


class OperationalEventCreateView(APIView):
    """Accepts operational events of any type and applies their impact."""

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = EventCreateSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)

        try:
            event = serializer.save()
        except IntegrityError as exc:
            return Response(
                {"detail": "Failed to persist event", "error": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = EventModelSerializer(event)
        return Response(data=serializer.data, status=status.HTTP_201_CREATED)
