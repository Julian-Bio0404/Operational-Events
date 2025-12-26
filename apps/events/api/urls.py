from django.urls import path

from .views import OperationalEventCreateView

urlpatterns = [
    path("events", OperationalEventCreateView.as_view(), name="api-events-create"),
]
