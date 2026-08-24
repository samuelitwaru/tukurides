from drf_spectacular.utils import extend_schema
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import User
from rest.serializers.auth import (
    PassengerLoginSerializer,
    PassengerOTPVerifySerializer,
    PassengerSignupSerializer,
    RiderLoginSerializer,
    RiderOTPVerifySerializer,
)

_TOKEN_RESPONSE = {'type': 'object', 'properties': {'token': {'type': 'string'}, 'name': {'type': 'string'}}}
_OTP_RESPONSE = {'type': 'object', 'properties': {'detail': {'type': 'string'}}}


class PassengerSignupView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=PassengerSignupSerializer,
        responses={201: _OTP_RESPONSE},
        summary='Passenger signup — sends OTP',
        tags=['Auth'],
    )
    def post(self, request):
        serializer = PassengerSignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, otp = serializer.save()
        # TODO: send otp via SMS to user.phone
        return Response({'detail': 'OTP sent.', 'otp': otp}, status=201)


class PassengerVerifyOTPView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=PassengerOTPVerifySerializer,
        responses={200: _TOKEN_RESPONSE},
        summary='Verify passenger OTP (signup or login)',
        tags=['Auth'],
    )
    def post(self, request):
        serializer = PassengerOTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        passenger = serializer.validated_data['passenger']
        passenger.otp_verified = True
        passenger.otp_code = None
        passenger.otp_expires_at = None
        passenger.save(update_fields=['otp_verified', 'otp_code', 'otp_expires_at'])

        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'name': user.name})


class PassengerLoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=PassengerLoginSerializer,
        responses={200: _OTP_RESPONSE},
        summary='Passenger login — sends OTP',
        tags=['Auth'],
    )
    def post(self, request):
        phone_code = request.data.get('phone_code', '')
        phone_number = request.data.get('phone_number', '')
        if not User.objects.filter(phone_code=phone_code, phone_number=phone_number, role=User.PASSENGER).exists():
            return Response({'detail': 'No passenger account found for this phone number.'}, status=404)

        serializer = PassengerLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, otp = serializer.save()
        # TODO: send otp via SMS to user.phone
        return Response({'detail': 'OTP sent.', 'otp': otp})


class RiderLoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=RiderLoginSerializer,
        responses={200: _OTP_RESPONSE},
        summary='Rider login — sends OTP',
        tags=['Auth'],
    )
    def post(self, request):
        serializer = RiderLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, otp = serializer.save()
        # TODO: send otp via SMS to user.phone
        return Response({'detail': 'OTP sent.', 'otp': otp})


class RiderVerifyOTPView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=RiderOTPVerifySerializer,
        responses={200: _TOKEN_RESPONSE},
        summary='Verify rider OTP',
        tags=['Auth'],
    )
    def post(self, request):
        serializer = RiderOTPVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        rider = serializer.validated_data['rider']
        rider.otp_code = None
        rider.otp_expires_at = None
        rider.save(update_fields=['otp_code', 'otp_expires_at'])

        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'name': user.name})
