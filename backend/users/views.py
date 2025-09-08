from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from drf_spectacular.utils import extend_schema, OpenApiResponse
from django.contrib.auth import get_user_model

from .serializers import (
    LineLoginSerializer, 
    JWTTokenSerializer,
    UserSerializer
)
from .services import LineAuthService

User = get_user_model()


@extend_schema(
    request=LineLoginSerializer,
    responses={
        200: OpenApiResponse(
            response=JWTTokenSerializer,
            description="Authentication successful"
        ),
        400: OpenApiResponse(description="Invalid request data"),
        401: OpenApiResponse(description="Authentication failed"),
    },
    summary="LINE Login Authentication",
    description="Authenticate user with LINE access token and return JWT token pair"
)
@api_view(['POST'])
@permission_classes([AllowAny])
def line_login(request):
    """
    Authenticate user with LINE access token and return JWT tokens
    """
    serializer = LineLoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            serializer.errors, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    access_token = serializer.validated_data['access_token']
    
    try:
        user, tokens = LineAuthService.authenticate_line_user(access_token)
        
        response_data = {
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'user': UserSerializer(user).data
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_401_UNAUTHORIZED
        )



@extend_schema(
    responses={
        200: OpenApiResponse(
            response=UserSerializer,
            description="User profile retrieved successfully"
        ),
        401: OpenApiResponse(description="Authentication required"),
    },
    summary="Get Current User Profile",
    description="Get the current authenticated user's profile"
)
@api_view(['GET'])
def current_user(request):
    """
    Get current authenticated user profile
    """
    # Check if user is authenticated
    if not request.user.is_authenticated:
        return Response(
            {'error': 'Authentication required'}, 
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@extend_schema(
    responses={
        200: OpenApiResponse(description="Logout successful"),
        401: OpenApiResponse(description="Authentication required"),
    },
    summary="Logout",
    description="Logout current user by blacklisting refresh token"
)
@api_view(['POST'])
def logout(request):
    """
    Logout user by blacklisting refresh token
    """
    # Check if user is authenticated
    if not request.user.is_authenticated:
        return Response(
            {'error': 'Authentication required'}, 
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    try:
        from rest_framework_simplejwt.tokens import RefreshToken
        from rest_framework_simplejwt.exceptions import TokenError
        
        # Get refresh token from request body
        refresh_token = request.data.get('refresh')
        
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass  # Token already invalid or blacklisted
        
        return Response(
            {'message': 'Successfully logged out'}, 
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )



