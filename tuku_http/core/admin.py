from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Order, Passenger, PaymentMethod, Rider, Tuku, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('phone', 'name', 'role', 'is_active', 'is_staff', 'created_at')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('phone', 'name')
    ordering = ('-created_at',)
    fieldsets = (
        (None, {'fields': ('phone_code', 'phone_number', 'phone', 'password')}),
        ('Personal', {'fields': ('name', 'role')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            'fields': ('phone_code', 'phone_number', 'name', 'role', 'password1', 'password2'),
        }),
    )
    readonly_fields = ('phone',)


@admin.register(Passenger)
class PassengerAdmin(admin.ModelAdmin):
    list_display = ('user', 'otp_verified')
    list_filter = ('otp_verified',)
    search_fields = ('user__name', 'user__phone')


@admin.register(Rider)
class RiderAdmin(admin.ModelAdmin):
    list_display = ('user', 'license_number')
    search_fields = ('user__name', 'user__phone', 'license_number')


@admin.register(Tuku)
class TukuAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'type', 'make', 'model', 'rider', 'is_available')
    list_filter = ('type', 'is_available')
    search_fields = ('plate_number', 'make', 'model', 'rider__user__name')


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('passenger', 'type', 'account_number', 'is_default', 'created_at')
    list_filter = ('type', 'is_default')
    search_fields = ('account_number', 'passenger__user__name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'passenger', 'tuku', 'status', 'fare', 'created_at')
    list_filter = ('status',)
    search_fields = ('passenger__user__name', 'tuku__plate_number', 'pickup_address', 'destination_address')
    readonly_fields = ('created_at', 'started_at', 'ended_at')
