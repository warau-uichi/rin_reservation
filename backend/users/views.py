from django.contrib.auth import authenticate, get_user_model
from django.db import models
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from staff.models import StaffGroup
from staff.permissions import IsStaffMember

from .serializers import (
    CustomerCreateSerializer,
    CustomerSearchSerializer,
    JWTTokenSerializer,
    LineLoginSerializer,
    UserSerializer,
)
from .services import LineAuthService

User = get_user_model()


@extend_schema(
    request=LineLoginSerializer,
    responses={
        200: OpenApiResponse(
            response=JWTTokenSerializer,
            description="Authentication successful",
        ),
        400: OpenApiResponse(description="Invalid request data"),
        401: OpenApiResponse(description="Authentication failed"),
    },
    summary="LINE Login Authentication",
    description="Authenticate user with LINE access token and return JWT token pair",
)
@api_view(["POST"])
@permission_classes([AllowAny])
def line_login(request):
    """Authenticate user with LINE access token and return JWT tokens"""
    serializer = LineLoginSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    access_token = serializer.validated_data["access_token"]

    try:
        user, tokens = LineAuthService.authenticate_line_user(access_token)

        response_data = {
            "access": tokens["access"],
            "refresh": tokens["refresh"],
            "user": UserSerializer(user).data,
        }

        return Response(response_data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_401_UNAUTHORIZED,
        )


@extend_schema(
    responses={
        200: OpenApiResponse(
            response=UserSerializer,
            description="User profile retrieved successfully",
        ),
        401: OpenApiResponse(description="Authentication required"),
    },
    summary="Get Current User Profile",
    description="Get the current authenticated user's profile",
)
@api_view(["GET"])
def current_user(request):
    """Get current authenticated user profile"""
    # Check if user is authenticated
    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@extend_schema(
    responses={
        200: OpenApiResponse(description="Logout successful"),
        401: OpenApiResponse(description="Authentication required"),
    },
    summary="Logout",
    description="Logout current user by blacklisting refresh token",
)
@api_view(["POST"])
def logout(request):
    """Logout user by blacklisting refresh token"""
    # Check if user is authenticated
    if not request.user.is_authenticated:
        return Response(
            {"error": "Authentication required"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    try:
        from rest_framework_simplejwt.exceptions import TokenError
        from rest_framework_simplejwt.tokens import RefreshToken

        # Get refresh token from request body
        refresh_token = request.data.get("refresh")

        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass  # Token already invalid or blacklisted

        return Response(
            {"message": "Successfully logged out"},
            status=status.HTTP_200_OK,
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST,
        )


@extend_schema(
    responses={
        200: OpenApiResponse(
            response=JWTTokenSerializer,
            description="Staff authentication successful",
        ),
        400: OpenApiResponse(description="Invalid credentials"),
        403: OpenApiResponse(description="User is not a staff member"),
    },
    summary="Staff Login",
    description="Authenticate staff user with email/username and return JWT token pair",
)
@api_view(["POST"])
@permission_classes([AllowAny])
def staff_login(request):
    """Authenticate staff users using username/email and password."""
    import logging

    logging.warning(f"Staff login attempt with data: {request.data}")

    identifier = request.data.get("username") or request.data.get("email")
    password = request.data.get("password")

    if not identifier or not password:
        return Response(
            {"error": "username/email and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(request, username=identifier, password=password)
    if not user:
        # fallback: try email lookup if authenticate didn't use email field
        try:
            user_obj = User.objects.get(email=identifier)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None

    if not user:
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Ensure user is associated with staff profile or group
    if not user.is_superuser and not StaffGroup.user_in_staff_groups(user):
        return Response(
            {"error": "User is not authorized as staff"},
            status=status.HTTP_403_FORBIDDEN,
        )

    refresh = RefreshToken.for_user(user)
    data = {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data,
    }

    return Response(data, status=status.HTTP_200_OK)


@extend_schema(
    responses={
        200: OpenApiResponse(
            response=CustomerSearchSerializer(many=True),
            description="Customer search results",
        ),
        403: OpenApiResponse(description="User is not staff"),
    },
    summary="Customer Search",
    description="Search customers by name, email, or phone",
)
@api_view(["GET"])
@permission_classes([IsStaffMember])
def customer_search(request):
    query = request.query_params.get("query", "").strip()
    try:
        limit = int(request.query_params.get("limit", 20))
    except (TypeError, ValueError):
        limit = 20
    limit = max(1, min(limit, 50))

    qs = User.objects.filter(staff_profile__isnull=True)
    if query:
        qs = qs.filter(
            models.Q(display_name__icontains=query)
            | models.Q(email__icontains=query)
            | models.Q(phone__icontains=query),
        )

    qs = qs.order_by("-created_at")[:limit]
    serializer = CustomerSearchSerializer(qs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    request=CustomerCreateSerializer,
    responses={
        201: OpenApiResponse(
            response=CustomerCreateSerializer,
            description="Customer created",
        ),
        400: OpenApiResponse(description="Invalid data"),
        403: OpenApiResponse(description="User is not staff"),
    },
    summary="Create Customer",
    description="Create a new customer record for phone or walk-in reservations",
)
@api_view(["POST"])
@permission_classes([IsStaffMember])
def customer_create(request):
    serializer = CustomerCreateSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            CustomerSearchSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
