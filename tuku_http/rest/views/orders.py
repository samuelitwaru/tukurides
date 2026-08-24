from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import Order, User
from rest.permissions import IsPassenger
from rest.serializers.orders import CreateOrderSerializer, OrderSerializer


class OrderCreateView(APIView):
    permission_classes = [IsPassenger]

    @extend_schema(
        request=CreateOrderSerializer,
        responses={201: OrderSerializer},
        summary='Create an order',
        tags=['Orders'],
    )
    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(OrderSerializer(order).data, status=201)


class OrderDetailView(APIView):
    @extend_schema(
        responses={200: OrderSerializer},
        summary='Get order details',
        tags=['Orders'],
    )
    def get(self, request, order_id):
        user = request.user
        try:
            if user.role == User.PASSENGER:
                order = Order.objects.get(pk=order_id, passenger=user.passenger_profile)
            elif user.role == User.RIDER:
                order = Order.objects.get(pk=order_id, tuku__rider=user.rider_profile)
            else:
                return Response({'detail': 'Forbidden.'}, status=403)
        except Order.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=404)

        return Response(OrderSerializer(order).data)


class OrderCancelView(APIView):
    permission_classes = [IsPassenger]

    @extend_schema(
        request=None,
        responses={200: OrderSerializer},
        summary='Cancel an order',
        tags=['Orders'],
    )
    def patch(self, request, order_id):
        try:
            order = Order.objects.get(pk=order_id, passenger=request.user.passenger_profile)
        except Order.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=404)

        if order.status not in (Order.PENDING, Order.ACCEPTED):
            return Response({'detail': f'Cannot cancel an order with status "{order.status}".'}, status=400)

        order.status = Order.CANCELLED
        order.save(update_fields=['status'])
        return Response(OrderSerializer(order).data)
