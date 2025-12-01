# Python modules
import pytest
from http import HTTPStatus
# Django modules
from django.test.client import Client
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
)
# Project modules
from apps.courses.models import Course, Lesson


def test_authorized_user_can_access_courses(
        simple_client_with_token,
        courses_list_url,
):
    """Tests if authorized user gets the courses list."""
    response = simple_client_with_token.get(courses_list_url)
    assert response.status_code == HTTPStatus.OK


def test_anonymous_cant_access_courses(
        anonymous_client,
        courses_list_url,
):
    response = anonymous_client.get(courses_list_url)
    assert response.status_code == HTTPStatus.UNAUTHORIZED
