from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.core.cache import cache
from django.db.models import Sum, Count, Prefetch

from collects.models import Collect, Payment
from collects.serializers import (
    CollectListSerializer,
    CollectDetailSerializer,
    CollectCreateSerializer,
    PaymentSerializer,
    PaymentCreateSerializer
)
from collects.utils import send_collect_created_email, send_payment_created_email


class CollectViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Collect.objects.select_related('author').prefetch_related(
            Prefetch(
                'payments',
                queryset=Payment.objects.select_related('donor')
            )
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return CollectListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return CollectCreateSerializer
        return CollectDetailSerializer

    def list(self, request, *args, **kwargs):
        cache_key = 'collects_list'
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, 300)  # 5 минут
        return response

    def retrieve(self, request, *args, **kwargs):
        collect_id = kwargs.get('pk')
        cache_key = f'collect_{collect_id}'
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        response = super().retrieve(request, *args, **kwargs)
        cache.set(cache_key, response.data, 300)  # 5 минут
        return response

    def perform_create(self, serializer):
        collect = serializer.save(author=self.request.user)
        send_collect_created_email(collect)
        cache.delete('collects_list')

    def perform_update(self, serializer):
        collect = serializer.save()
        cache.delete('collects_list')
        cache.delete(f'collect_{collect.id}')

    def perform_destroy(self, instance):
        cache.delete('collects_list')
        cache.delete(f'collect_{instance.id}')
        instance.delete()


class PaymentViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Payment.objects.select_related('donor', 'collect')

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return PaymentCreateSerializer
        return PaymentSerializer

    def perform_create(self, serializer):
        payment = serializer.save(donor=self.request.user)
        send_payment_created_email(payment)

        cache.delete('collects_list')
        cache.delete(f'collect_{payment.collect.id}')
