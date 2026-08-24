from rest_framework import serializers

from core.models import Passenger, Rider, User
from rest.otp import generate_otp, is_expired, otp_expiry


class PassengerSignupSerializer(serializers.Serializer):
    phone_code = serializers.CharField(max_length=10)
    phone_number = serializers.CharField(max_length=20)
    name = serializers.CharField(max_length=255)
    date_of_birth = serializers.DateField()

    def validate(self, data):
        if User.objects.filter(phone_code=data['phone_code'], phone_number=data['phone_number']).exists():
            raise serializers.ValidationError('A user with this phone number already exists.')
        return data

    def create(self, validated_data):
        user = User.objects.create_user(
            phone_code=validated_data['phone_code'],
            phone_number=validated_data['phone_number'],
            name=validated_data['name'],
            role=User.PASSENGER,
        )
        user.date_of_birth = validated_data['date_of_birth']
        user.save(update_fields=['date_of_birth'])
        otp = generate_otp()
        Passenger.objects.create(user=user, otp_code=otp, otp_expires_at=otp_expiry())
        return user, otp


class PassengerLoginSerializer(serializers.Serializer):
    phone_code = serializers.CharField(max_length=10)
    phone_number = serializers.CharField(max_length=20)

    def validate(self, data):
        try:
            user = User.objects.get(
                phone_code=data['phone_code'],
                phone_number=data['phone_number'],
                role=User.PASSENGER,
            )
        except User.DoesNotExist:
            raise serializers.ValidationError('No passenger account found for this phone number.')

        if not user.passenger_profile.otp_verified:
            raise serializers.ValidationError('Phone number not verified. Please complete signup verification first.')

        data['user'] = user
        return data

    def save(self):
        user = self.validated_data['user']
        otp = generate_otp()
        passenger = user.passenger_profile
        passenger.otp_code = otp
        passenger.otp_expires_at = otp_expiry()
        passenger.save(update_fields=['otp_code', 'otp_expires_at'])
        return user, otp


class PassengerOTPVerifySerializer(serializers.Serializer):
    phone_code = serializers.CharField(max_length=10)
    phone_number = serializers.CharField(max_length=20)
    otp_code = serializers.CharField(max_length=6)

    def validate(self, data):
        try:
            user = User.objects.get(
                phone_code=data['phone_code'],
                phone_number=data['phone_number'],
                role=User.PASSENGER,
            )
        except User.DoesNotExist:
            raise serializers.ValidationError('User not found.')

        passenger = user.passenger_profile
        if passenger.otp_code != data['otp_code']:
            raise serializers.ValidationError('Invalid OTP code.')
        if is_expired(passenger.otp_expires_at):
            raise serializers.ValidationError('OTP has expired.')

        data['user'] = user
        data['passenger'] = passenger
        return data


class RiderLoginSerializer(serializers.Serializer):
    phone_code = serializers.CharField(max_length=10)
    phone_number = serializers.CharField(max_length=20)

    def validate(self, data):
        try:
            user = User.objects.get(
                phone_code=data['phone_code'],
                phone_number=data['phone_number'],
                role=User.RIDER,
            )
        except User.DoesNotExist:
            raise serializers.ValidationError('No rider account found for this phone number.')

        data['user'] = user
        return data

    def save(self):
        user = self.validated_data['user']
        otp = generate_otp()
        rider = user.rider_profile
        rider.otp_code = otp
        rider.otp_expires_at = otp_expiry()
        rider.save(update_fields=['otp_code', 'otp_expires_at'])
        return user, otp


class RiderOTPVerifySerializer(serializers.Serializer):
    phone_code = serializers.CharField(max_length=10)
    phone_number = serializers.CharField(max_length=20)
    otp_code = serializers.CharField(max_length=6)

    def validate(self, data):
        try:
            user = User.objects.get(
                phone_code=data['phone_code'],
                phone_number=data['phone_number'],
                role=User.RIDER,
            )
        except User.DoesNotExist:
            raise serializers.ValidationError('User not found.')

        rider = user.rider_profile
        if rider.otp_code != data['otp_code']:
            raise serializers.ValidationError('Invalid OTP code.')
        if is_expired(rider.otp_expires_at):
            raise serializers.ValidationError('OTP has expired.')

        data['user'] = user
        data['rider'] = rider
        return data
