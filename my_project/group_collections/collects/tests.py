from django.test import TestCase
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import timedelta
from decimal import Decimal
from users.models import User
from collects.models import Collect, Payment

class CollectModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@gmail.com',
            password='testpass123')
        self.future_date = timezone.now() + timedelta(days=30)

    def test_create_collect(self):
        collect = Collect.objects.create(
            author=self.user,
            title='Test Collection',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('1000.00'),
            end_date=self.future_date)

        self.assertEqual(collect.title, 'Test Collection')
        self.assertEqual(collect.author, self.user)
        self.assertEqual(collect.collected_amount, 0)

    def test_collect_with_past_end_date(self):
        past_date = timezone.now() - timedelta(days=1)
        collect = Collect(
            author=self.user,
            title='Test Collection',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('1000.00'),
            end_date=past_date)

        with self.assertRaises(ValidationError):
            collect.full_clean()

    def test_collected_amount_calculation(self):
        collect = Collect.objects.create(
            author=self.user,
            title='Test Collection',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('1000.00'),
            end_date=self.future_date)

        Payment.objects.create(
            collect=collect,
            donor=self.user,
            amount=Decimal('100.00'))

        Payment.objects.create(
            collect=collect,
            donor=self.user,
            amount=Decimal('200.00'))

        self.assertEqual(collect.collected_amount, Decimal('300.00'))

    def test_contributors_count(self):
        user2 = User.objects.create_user(
            username='testuser2',
            email='test2@gmail.com',
            password='testpass123')

        collect = Collect.objects.create(
            author=self.user,
            title='Test Collection',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('1000.00'),
            end_date=self.future_date)

        Payment.objects.create(
            collect=collect,
            donor=self.user,
            amount=Decimal('100.00'))
        Payment.objects.create(
            collect=collect,
            donor=user2,
            amount=Decimal('200.00'))
        Payment.objects.create(
            collect=collect,
            donor=self.user,
            amount=Decimal('50.00'))

        self.assertEqual(collect.contributors_count, 2)


class PaymentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@gmail.com',
            password='testpass123')

        self.future_date = timezone.now() + timedelta(days=30)
        self.collect = Collect.objects.create(
            author=self.user,
            title='Test Collection',
            occasion='birthday',
            description='Test description',
            target_amount=Decimal('1000.00'),
            end_date=self.future_date)

    def test_create_payment(self):
        payment = Payment.objects.create(
            collect=self.collect,
            donor=self.user,
            amount=Decimal('100.00'))
        self.assertEqual(payment.amount, Decimal('100.00'))
        self.assertEqual(payment.donor, self.user)
        self.assertEqual(payment.collect, self.collect)

    def test_payment_negative_amount(self):
        payment = Payment(
            collect=self.collect,
            donor=self.user,
            amount=Decimal('-100.00'))
        with self.assertRaises(ValidationError):
            payment.full_clean()
