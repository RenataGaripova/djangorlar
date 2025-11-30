# Python modules
from typing import Any

# Django modules
from rest_framework.viewsets import (
    ViewSet,
)
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_204_NO_CONTENT,
    HTTP_400_BAD_REQUEST,
    HTTP_404_NOT_FOUND,
)
from rest_framework.permissions import (
    IsAuthenticated,
)
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.pagination import PageNumberPagination
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from django.db.models import QuerySet, Count, F

# Project modules
from .models import Lesson, Course
from .serializers import (
    CourseBaseSerializer,
    CourseRetrieveSerializer,
    LessonSerializer,
)
from .permissions import IsOwnerOrReadOnly


class CourseViewSet(ViewSet):
    """Course View set."""

    pagination_class = PageNumberPagination

    def get_permissions(self):
        """
        Instantiates and returns the
        list of permissions that this view requires.
        """
        if self.action in ["list", "create", "retrieve", "get_course_lessons"]:
            permission_classes = [IsAuthenticated]
        elif self.action in [
            "update",
            "partial_update",
            "destroy",
            "activate_course",
            "deactivate_course",
            "add_course_lesson",
        ]:
            permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def list(
        self,
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles GET requests to list of courses.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing a list of all courses.
        """
        is_active: bool = kwargs.get("is_active") or True
        courses: QuerySet[Course] = Course.objects.filter(
            is_active=is_active,
        ).annotate(lessons_count=Count("lessons__id"))

        serializer: CourseRetrieveSerializer = CourseRetrieveSerializer(
            courses, many=True,
        )
        return DRFResponse(data=serializer.data, status=HTTP_200_OK)

    def create(
        self,
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles POST requests to create a new course.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about new course.
        """
        serializer: CourseBaseSerializer = CourseBaseSerializer(
            data=request.data,
        )

        if not serializer.is_valid():
            return DRFResponse(
                data=serializer.errors,
                status=HTTP_400_BAD_REQUEST,
            )

        serializer.save(
            owner=request.user,
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_201_CREATED,
        )

    def retrieve(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles GET requests to a single course.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about specified course.
        """

        try:
            course: Course = Course.objects.filter(
                pk=pk).annotate(lessons_count=Count("lessons__id")).first()
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        serializer: CourseRetrieveSerializer = CourseRetrieveSerializer(
            course,
        )

        return DRFResponse(data=serializer.data, status=HTTP_200_OK)

    def update(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles PUT requests to a single course.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing updated
                information about specified course.
        """

        try:
            course: Course = Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        self.check_object_permissions(request=request, obj=course)

        serializer: CourseBaseSerializer = CourseBaseSerializer(
            course, data=request.data,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return DRFResponse(data=serializer.data, status=HTTP_200_OK)

    def partial_update(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles PATCh requests to a single course.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing updated
                information about specified course.
        """
        try:
            course: Course = Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        self.check_object_permissions(request=request, obj=course)

        serializer: CourseBaseSerializer = CourseBaseSerializer(
            course, data=request.data, partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return DRFResponse(data=serializer.data, status=HTTP_200_OK)

    def destroy(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles DELETE requests to a course.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                Status of the response.
        """
        try:
            course: Course = Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )
        self.check_object_permissions(request=request, obj=course)
        course.delete()
        return DRFResponse(
            status=HTTP_204_NO_CONTENT,
        )

    @action(
        methods=["POST"],
        detail=True,
        url_name="activate",
        url_path="activate",
    )
    def activate_course(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles POST requests to activate a course.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about activated course.
        """
        try:
            course: Course = Course.objects.filter(
                pk=pk).annotate(lessons_count=Count("lessons__id")).first()
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )
        self.check_object_permissions(request=request, obj=course)
        course.is_active = True
        course.save()

        serializer: CourseRetrieveSerializer = CourseRetrieveSerializer(
            course,
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK,
        )

    @action(
        methods=["POST"],
        detail=True,
        url_name="deactivate",
        url_path="deactivate",
    )
    def deactivate_course(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles POST requests to deactivate a course.

        Parameters:
            request: DRFRequest
                The request object.
            pk: int
                Course's id.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about deactivated course.
        """
        try:
            course: Course = Course.objects.filter(
                pk=pk).annotate(lessons_count=Count("lessons__id")).first()
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )
        self.check_object_permissions(request=request, obj=course)
        course.is_active = False
        course.save()

        serializer: CourseRetrieveSerializer = CourseRetrieveSerializer(
            course,
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK,
        )

    @action(
        methods=["GET"],
        detail=True,
        url_name="course_lessons",
        url_path="lessons",
    )
    def get_course_lessons(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        try:
            course: Course = Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        lessons: QuerySet[Lesson] = course.lessons.filter(
            deleted_at__isnull=True)

        serializer: LessonSerializer = LessonSerializer(
            lessons, many=True,
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK,
        )


class LessonViewSet(ViewSet):
    """Lesson ViewSet."""

    pagination_class = PageNumberPagination

    def get_permissions(self):
        """
        Instantiates and returns the
        list of permissions that this view requires.
        """
        permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def list(
        self,
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles GET requests to list of courses.
        """
        return DRFResponse([])

    def retrieve(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles GET requests to list of courses.
        """
        return DRFResponse({})

    def create(
        self,
        request: DRFRequest,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles POST requests to create a new lesson.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about new course.
        """
        course_id: int = request.data.get("course")

        try:
            course: Course = Course.objects.get(pk=course_id)
        except Course.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Course with id={course_id} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        if request.user != course.owner:
            raise PermissionDenied(
                "You can't add lessons to a course of the other owner."
            )

        serializer: LessonSerializer = LessonSerializer(
            data=request.data,
        )

        if not serializer.is_valid():
            return DRFResponse(
                data=serializer.errors,
                status=HTTP_400_BAD_REQUEST,
            )

        serializer.save(course=course)

        return DRFResponse(
            data=serializer.data,
            status=HTTP_201_CREATED,
        )

    def destroy(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles DELETE requests to a course.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                Status of the response.
        """

        try:
            lesson: Lesson = Lesson.objects.get(pk=pk)
        except Lesson.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Lesson with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        if request.user != lesson.course.owner:
            raise PermissionDenied(
                "You can't delete lessons of the other owner."
            )

        lesson.delete()
        return DRFResponse(
            status=HTTP_204_NO_CONTENT,
        )

    @action(
        methods=["PUT"],
        detail=True,
        url_name="move_lesson",
        url_path="move",
    )
    def move_lesson(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles PUT requests to move an existing lesson.

        Parameters:
            request: DRFRequest
                The request object.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about moved lesson.
        """

        before_lesson_id: int = request.data.get("before_lesson_id")

        try:
            lesson: Lesson = Lesson.objects.get(pk=pk)
        except Lesson.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Lesson with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        course: int = lesson.course
        old_order: float = lesson.order

        if request.user != course.owner:
            raise PermissionDenied(
                "You can't modify lessons of the other owner."
            )

        lessons: QuerySet[Lesson] = Lesson.objects.filter(
            course=course).order_by("order")

        if before_lesson_id:
            try:
                before_lesson: Lesson = Lesson.objects.get(
                    pk=before_lesson_id)
            except Lesson.DoesNotExist:
                return DRFResponse(
                    data={
                        "before_lesson_id": [
                            f"Before lesson with id={before_lesson_id}"
                            f"does not exist."
                            ]
                    },
                    status=HTTP_404_NOT_FOUND,
                )
            new_order: float = before_lesson.order
        else:
            last_order: float = lessons.last().order if lessons.exist() else 0
            new_order: float = last_order + 1

        lesson.order = None
        lesson.save()

        if new_order < old_order:
            lessons.filter(
                order__gte=new_order, order__lt=old_order).update(
                    order=F("order")+1
                )
        else:
            lessons.filter(
                order__gt=old_order, order__lte=new_order).update(
                    order=F("order")-1
                )

        lesson.order = new_order
        lesson.save()

        serializer: LessonSerializer = LessonSerializer(
            lesson,
        )
        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK,
        )

    @action(
        methods=["POST"],
        detail=True,
        url_name="publish_lesson",
        url_path="publish",
    )
    def publish_lesson(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles POST requests to publish a lesson.

        Parameters:
            request: DRFRequest
                The request object.
            pk: int
                Lesson's id.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about published lesson.
        """

        try:
            lesson: Lesson = Lesson.objects.get(pk=pk)
        except Lesson.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Lesson with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        if request.user != lesson.course.owner:
            raise PermissionDenied(
                "You can't publish lessons of the other owner."
            )

        lesson.is_published = True
        lesson.save()

        serializer: LessonSerializer = LessonSerializer(
            lesson,
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK,
        )

    @action(
        methods=["POST"],
        detail=True,
        url_name="unpublish_lesson",
        url_path="unpublish",
    )
    def unpublish_lesson(
        self,
        request: DRFRequest,
        pk: int,
        *args: tuple[Any, ...],
        **kwargs: dict[Any, Any],
    ) -> DRFResponse:
        """
        Handles POST requests to unpublish a lesson.

        Parameters:
            request: DRFRequest
                The request object.
            pk: int
                Lesson's id.
            *args: list
                Additional positional arguments.
            **kwargs: dict
                Additional keyword arguments.

        Returns:
            DRFResponse
                A response containing information about unpublished lesson.
        """

        try:
            lesson: Lesson = Lesson.objects.get(pk=pk)
        except Lesson.DoesNotExist:
            return DRFResponse(
                data={
                    "pk": [f"Lesson with id={pk} does not exist."]
                },
                status=HTTP_404_NOT_FOUND,
            )

        if request.user != lesson.course.owner:
            raise PermissionDenied(
                "You can't unpublish lessons of the other owner."
            )

        lesson.is_published = False
        lesson.save()

        serializer: LessonSerializer = LessonSerializer(
            lesson,
        )

        return DRFResponse(
            data=serializer.data,
            status=HTTP_200_OK,
        )
