from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, phone_code, phone_number, name, role, password=None):
        if not phone_code or not phone_number:
            raise ValueError('Phone code and phone number are required')
        user = self.model(phone_code=phone_code, phone_number=phone_number, name=name, role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_code, phone_number, name, password=None):
        user = self.create_user(phone_code, phone_number, name, role=User.ADMIN, password=password)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    PASSENGER = 'passenger'
    RIDER = 'rider'
    ADMIN = 'admin'
    ROLE_CHOICES = [
        (PASSENGER, 'Passenger'),
        (RIDER, 'Rider'),
        (ADMIN, 'Admin'),
    ]

    phone_code = models.CharField(max_length=10)
    phone_number = models.CharField(max_length=20)
    phone = models.CharField(max_length=30, unique=True, editable=False)
    name = models.CharField(max_length=255)
    date_of_birth = models.DateField(blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = ['name']

    class Meta:
        db_table = 'users'
        unique_together = [('phone_code', 'phone_number')]

    def save(self, *args, **kwargs):
        self.phone = f'{self.phone_code}{self.phone_number}'
        super().save(*args, **kwargs)


class Passenger(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='passenger_profile')
    otp_verified = models.BooleanField(default=False)
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_expires_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'passengers'

    def __str__(self):
        return self.user.name


class Rider(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='rider_profile')
    license_number = models.CharField(max_length=50)
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_expires_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'riders'

    def __str__(self):
        return self.user.name


class Tuku(models.Model):
    PASSENGER = 'passenger'
    CARGO = 'cargo'
    TYPE_CHOICES = [
        (PASSENGER, 'Passenger'),
        (CARGO, 'Cargo'),
    ]

    rider = models.ForeignKey(Rider, on_delete=models.CASCADE, related_name='tukus')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    plate_number = models.CharField(max_length=20, unique=True)
    photo_url = models.URLField(blank=True, null=True)
    is_available = models.BooleanField(default=False)

    class Meta:
        db_table = 'tukus'

    def __str__(self):
        return f'{self.get_type_display()} — {self.plate_number}'


class PaymentMethod(models.Model):
    MOBILE_MONEY = 'mobile_money'
    TYPE_CHOICES = [
        (MOBILE_MONEY, 'Mobile Money'),
    ]

    passenger = models.ForeignKey(Passenger, on_delete=models.CASCADE, related_name='payment_methods')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=MOBILE_MONEY)
    account_number = models.CharField(max_length=50)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payment_methods'

    def __str__(self):
        return f'{self.get_type_display()} — {self.account_number}'


class Order(models.Model):
    PENDING = 'pending'
    ACCEPTED = 'accepted'
    IN_PROGRESS = 'in_progress'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (ACCEPTED, 'Accepted'),
        (IN_PROGRESS, 'In Progress'),
        (COMPLETED, 'Completed'),
        (CANCELLED, 'Cancelled'),
    ]

    passenger = models.ForeignKey(Passenger, on_delete=models.PROTECT, related_name='orders')
    tuku = models.ForeignKey(Tuku, on_delete=models.PROTECT, related_name='orders', null=True, blank=True)
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.PROTECT, null=True, blank=True)

    pickup_lat = models.DecimalField(max_digits=9, decimal_places=6)
    pickup_lng = models.DecimalField(max_digits=9, decimal_places=6)
    pickup_address = models.CharField(max_length=500)

    destination_lat = models.DecimalField(max_digits=9, decimal_places=6)
    destination_lng = models.DecimalField(max_digits=9, decimal_places=6)
    destination_address = models.CharField(max_length=500)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    fare = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'orders'

    def __str__(self):
        return f'Order #{self.pk} — {self.status}'
