import random
from datetime import timedelta

from django.utils import timezone

OTP_EXPIRY_MINUTES = 10


def generate_otp():
    return str(random.randint(100000, 999999))


def otp_expiry():
    return timezone.now() + timedelta(minutes=OTP_EXPIRY_MINUTES)


def is_expired(expires_at):
    return expires_at is None or expires_at < timezone.now()
