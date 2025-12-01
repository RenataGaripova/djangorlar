# Python modules
import pytest

# Django modules
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

# Project modules
from apps.courses.models import Course, Lesson


@pytest.fixture
def owner(db) -> User:
    """Fixture for course's owner."""
    return User.objects.create(
        username="Author",
        email="author@gmail.com",
        password="12345,"
    )


@pytest.fixture
def simple_user(db) -> User:
    """Fixture for a simple user."""
    return User.objects.create(
        username="Simple_User",
        email="simple@gmail.com",
        password="12345,"
    )


@pytest.fixture
def anonymous_client() -> APIClient:
    api_client = APIClient()
    return api_client


@pytest.fixture
def owner_client_with_token(owner) -> APIClient:
    api_client = APIClient()
    refresh = RefreshToken.for_user(owner)
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
    )
    return api_client


@pytest.fixture
def simple_client_with_token(simple_user) -> APIClient:
    api_client = APIClient()
    refresh = RefreshToken.for_user(simple_user)
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
    )
    return api_client


@pytest.fixture
def course(owner: User) -> Course:
    """Course fixture."""
    return Course.objects.create(
        title='News Title Test (0)',
        owner=owner,
    )


@pytest.fixture
def lesson(course: Course) -> Lesson:
    """Lesson fixture."""
    return Course.objects.create(
        title='Lesson Title Test (0)',
        course=course,
        order=1.0,
        indentation=1,
    )


@pytest.fixture
def courses_list(owner: User) -> None:
    """Lesson list fixture."""
    Course.objects.bulk_create(
        Course(
            title=f"Course Title Test ({index})",
            owner=owner,
        )
        for index in range(5)
    )


@pytest.fixture
def lessons_list(course: Course) -> None:
    """Lesson list fixture."""
    Lesson.objects.bulk_create(
        Lesson(
            title=f"Lesson Title Test ({index})",
            course=course,
            order=index+1,
            indentation=1,
        )
        for index in range(15)
    )


@pytest.fixture
def courses_list_url():
    """Courses list url."""
    return reverse("courses:courses-list")
