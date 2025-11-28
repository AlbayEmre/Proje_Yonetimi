from django.contrib import admin
from django.urls import path, include
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework.permissions import AllowAny

schema_view = get_schema_view(
    openapi.Info(
        title="ML Project API",
        default_version="v1",
        description="ML Predictions + Auth System",
    ),
    public=True,
    permission_classes=[AllowAny],
)

urlpatterns = [
  #  path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/predict/", include("prediction.urls")),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0)),
]
