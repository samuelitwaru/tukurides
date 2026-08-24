from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import PaymentMethod
from rest.permissions import IsPassenger
from rest.serializers.passengers import CreatePaymentMethodSerializer, PaymentMethodSerializer


class PaymentMethodListView(APIView):
    permission_classes = [IsPassenger]

    @extend_schema(
        responses={200: PaymentMethodSerializer(many=True)},
        summary='List payment methods',
        tags=['Payment Methods'],
    )
    def get(self, request, passenger_id):
        if request.user.passenger_profile.pk != passenger_id:
            return Response({'detail': 'Forbidden.'}, status=403)

        methods = PaymentMethod.objects.filter(passenger_id=passenger_id).order_by('-is_default', 'created_at')
        return Response({'results': PaymentMethodSerializer(methods, many=True).data})


class PaymentMethodCreateView(APIView):
    permission_classes = [IsPassenger]

    @extend_schema(
        request=CreatePaymentMethodSerializer,
        responses={201: PaymentMethodSerializer},
        summary='Add a payment method',
        tags=['Payment Methods'],
    )
    def post(self, request, passenger_id):
        if request.user.passenger_profile.pk != passenger_id:
            return Response({'detail': 'Forbidden.'}, status=403)

        serializer = CreatePaymentMethodSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        pm = serializer.save()
        return Response(PaymentMethodSerializer(pm).data, status=201)


class PaymentMethodSetDefaultView(APIView):
    permission_classes = [IsPassenger]

    @extend_schema(
        request=None,
        responses={200: PaymentMethodSerializer},
        summary='Set default payment method',
        tags=['Payment Methods'],
    )
    def patch(self, request, passenger_id, method_id):
        if request.user.passenger_profile.pk != passenger_id:
            return Response({'detail': 'Forbidden.'}, status=403)

        passenger = request.user.passenger_profile
        try:
            pm = PaymentMethod.objects.get(pk=method_id, passenger=passenger)
        except PaymentMethod.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=404)

        passenger.payment_methods.filter(is_default=True).update(is_default=False)
        pm.is_default = True
        pm.save(update_fields=['is_default'])
        return Response(PaymentMethodSerializer(pm).data)
