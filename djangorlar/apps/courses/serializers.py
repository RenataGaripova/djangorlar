# Django modules
from rest_framework.serializers import (
    ModelSerializer,
    StringRelatedField,
    IntegerField,
)
from django.contrib.auth import get_user_model

# Project modules
from .models import (
    Course,
    Lesson,
)

User = get_user_model()


class UserSerializer(ModelSerializer):
    """User serializer."""

    class Meta:
        """Metadata."""
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active"
        ]


class CourseBaseSerializer(ModelSerializer):
    """Course serializer."""

    owner = StringRelatedField()

    class Meta:
        """Metadata."""
        model = Course
        fields = [
            "id",
            "title",
            "description",
            "is_active",
            "owner",
            "created_at",
            "updated_at",
            "deleted_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "created_at",
            "updated_at",
            "deleted_at"
        ]


class CourseRetrieveSerializer(ModelSerializer):
    """Course serializer."""

    owner = UserSerializer()
    lessons_count = IntegerField()

    class Meta:
        """Metadata."""
        model = Course
        fields = [
            "id",
            "title",
            "description",
            "is_active",
            "owner",
            "lessons_count",
            "created_at",
            "updated_at",
            "deleted_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "created_at",
            "updated_at",
            "deleted_at",
        ]


class LessonSerializer(ModelSerializer):
    """Lesson serializer."""

    class Meta:
        """Metadata."""
        model = Lesson
        fields = [
            "id",
            "title",
            "course",
            "content",
            "order",
            "indentation",
            "is_published",
            "created_at",
            "updated_at",
            "deleted_at"
        ]
        read_only_fields = [
            "id",
            "course",
            "created_at",
            "updated_at",
            "deleted_at",
        ]
