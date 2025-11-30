# Python modules
from typing import Any
from random import choice, choices, randint, uniform
from datetime import datetime

# Django modules
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from django.db.models import QuerySet
from django.utils import timezone
from django.contrib.auth.models import User 

# Project modules
from apps.courses.models import Course, Lesson


class Command(BaseCommand):
    help = "Generate tasks data for testing purposes"

    EMAIL_DOMAINS = (
        "example.com",
        "test.com",
        "sample.org",
        "demo.net",
        "mail.com",
    )
    SOME_WORDS = (
        "lorem",
        "ipsum",
        "dolor",
        "sit",
        "amet",
        "consectetur",
        "adipiscing",
        "elit",
        "sed",
        "do",
        "eiusmod",
        "tempor",
        "incididunt",
        "ut",
        "labore",
        "et",
        "dolore",
        "magna",
        "aliqua",
    )

    def __generate_users(self, user_count: int = 20) -> None:
        """
        Generates users for testing purposes.
        """

        USER_PASSWORD = make_password(password="12345")
        created_users: list[User] = []
        users_before: int = User.objects.count()

        for i in range(user_count):
            username: str = f"user{i+1}"
            email: str = f"user{i+1}@{choice(self.EMAIL_DOMAINS)}"
            first_name: str = choice(self.SOME_WORDS).capitalize()
            last_name: str = choice(self.SOME_WORDS).capitalize()
            created_users.append(
                User(
                    username=username,
                    email=email,
                    password=USER_PASSWORD,
                    first_name=first_name,
                    last_name=last_name,
                )
            )

        User.objects.bulk_create(created_users, ignore_conflicts=True)
        users_after: int = User.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {users_after - users_before} User records."
            )
        )

    def __generate_courses(self, count: int = 30) -> None:
        """
        Generates cart items for testing purposes.
        """

        created_items: list[Course] = []
        before: int = Course.objects.count()

        users: QuerySet[User] = User.objects.all()

        for i in range(count):
            created_items.append(
                Course(
                    title=f"Course № {i}",
                    owner=choice(users),
                )
            )

        Course.objects.bulk_create(created_items, ignore_conflicts=True)
        after: int = Course.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {after - before} Courses records."
            )
        )

    def __generate_lessons(self, count: int = 30) -> None:
        """
        Generates cart items for testing purposes.
        """

        created_items: list[Lesson] = []
        before: int = Lesson.objects.count()

        courses: QuerySet[Course] = Course.objects.all()

        for i in range(count):
            created_items.append(
                Lesson(
                    title=f"Lesson № {i}",
                    course=choice(courses),
                    order=uniform(1.0, 5.0),
                    indentation=randint(1, 5),
                    is_published=True,
                )
            )

        Lesson.objects.bulk_create(created_items, ignore_conflicts=True)
        after: int = Lesson.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Created {after - before} Lesson records."
            )
        )


    def handle(self, *args: tuple[Any, ...], **kwargs: dict[str, Any]) -> None:
        """Command entry point."""

        start_time: datetime = datetime.now()

        self.__generate_users(user_count=20)
        self.__generate_courses(count=30)
        self.__generate_lessons(count=50)

        self.stdout.write(
            "The whole process to generate data took: {} seconds".format(
                (datetime.now() - start_time).total_seconds()
            )
        )