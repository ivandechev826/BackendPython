from rest_framework import serializers
from collects.models import Collect, Payment
from users.serializers import UserSerializer


class CollectListSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    collected_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    contributors_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Collect
        fields = [
            'id',
            'author',
            'title',
            'occasion',
            'target_amount',
            'collected_amount',
            'contributors_count',
            'cover_image',
            'end_date',
            'created_at'
        ]


class PaymentSerializer(serializers.ModelSerializer):

    donor = UserSerializer(read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'collect', 'donor', 'amount', 'created_at']
        read_only_fields = ['donor', 'created_at']


class CollectDetailSerializer(serializers.ModelSerializer):

    author = UserSerializer(read_only=True)
    collected_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    contributors_count = serializers.IntegerField(read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Collect
        fields = [
            'id',
            'author',
            'title',
            'occasion',
            'description',
            'target_amount',
            'collected_amount',
            'contributors_count',
            'cover_image',
            'end_date',
            'created_at',
            'payments'
        ]


class CollectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Collect
        fields = [
            'title',
            'occasion',
            'description',
            'target_amount',
            'cover_image',
            'end_date'
        ]

    def validate_end_date(self, value):
        from django.utils import timezone
        if value <= timezone.now():
            raise serializers.ValidationError(
                'Дата окончания должна быть в будущем'
            )
        return value


class PaymentCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Payment
        fields = ['collect', 'amount']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Сумма должна быть положительной'
            )
        return value