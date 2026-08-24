from rest_framework import serializers

from core.models import PaymentMethod


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = ['id', 'type', 'account_number', 'is_default', 'created_at']
        read_only_fields = ['id', 'is_default', 'created_at']


class CreatePaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = ['type', 'account_number']

    def create(self, validated_data):
        passenger = self.context['request'].user.passenger_profile
        is_first = not passenger.payment_methods.exists()
        return PaymentMethod.objects.create(
            passenger=passenger,
            is_default=is_first,
            **validated_data,
        )
