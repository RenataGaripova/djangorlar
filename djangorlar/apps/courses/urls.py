# Django modules
from django.urls import include, path
from rest_framework.routers import DefaultRouter
# from rest_framework_nested.routers import NestedDefaultRouter

# Project modules
from .views import (
    CourseViewSet,
    LessonViewSet
)

app_name = "courses"

v1_router = DefaultRouter()
v1_router.register(
    "courses",
    CourseViewSet,
    basename="courses",
)
v1_router.register(
    "lessons",
    LessonViewSet,
    basename="lessons",
)

urlpatterns = [
    path("", include(v1_router.urls)),
]
