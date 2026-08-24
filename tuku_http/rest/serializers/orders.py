from rest_framework import serializers

from core.models import Order, PaymentMethod


class OrderSerializer(serializers.ModelSerializer):
    pickup = serializers.SerializerMethodField()
    destination = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'status', 'pickup', 'destination', 'fare', 'created_at', 'started_at', 'ended_at']

    def get_pickup(self, obj):
        return {'lat': str(obj.pickup_lat), 'lng': str(obj.pickup_lng), 'address': obj.pickup_address}

    def get_destination(self, obj):
        return {'lat': str(obj.destination_lat), 'lng': str(obj.destination_lng), 'address': obj.destination_address}


class CreateOrderSerializer(serializers.Serializer):
    pickup_lat = serializers.DecimalField(max_digits=9, decimal_places=6)
    pickup_lng = serializers.DecimalField(max_digits=9, decimal_places=6)
    pickup_address = serializers.CharField(max_length=500)
    destination_lat = serializers.DecimalField(max_digits=9, decimal_places=6)
    destination_lng = serializers.DecimalField(max_digits=9, decimal_places=6)
    destination_address = serializers.CharField(max_length=500)
    payment_method_id = serializers.IntegerField(required=False, allow_null=True)

    def validate_payment_method_id(self, value):
        if value is None:
            return value
        passenger = self.context['request'].user.passenger_profile
        if not PaymentMethod.objects.filter(pk=value, passenger=passenger).exists():
            raise serializers.ValidationError('Payment method not found.')
        return value

    def create(self, validated_data):
        passenger = self.context['request'].user.passenger_profile
        payment_method_id = validated_data.pop('payment_method_id', None)
        return Order.objects.create(
            passenger=passenger,
            payment_method_id=payment_method_id,
            **validated_data,
        )
