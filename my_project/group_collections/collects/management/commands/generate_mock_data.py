from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from faker import Faker
import random
from users.models import User
from collects.models import Collect, Payment


class Command(BaseCommand):
    help = 'Генерация моковых данных для базы данных'
    def add_arguments(self, parser):
        parser.add_argument('--users',type=int,default=100,help='Количество пользователей для создания')
        parser.add_argument('--collects',type=int,default=500,help='Количество сборов для создания')
        parser.add_argument('--payments',type=int,default=2000,help='Количество платежей для создания')

    def handle(self, *args, **options):
        fake = Faker('ru_RU')
        users_count = options['users']
        collects_count = options['collects']
        payments_count = options['payments']
        self.stdout.write('Создание пользователей...')
        users = []
        for i in range(users_count):
            username = fake.user_name() + str(i)
            email = f'{username}@gmail.com'
            user = User.objects.create_user(
                username=username,
                email=email,
                password='password123',
                first_name=fake.first_name(),
                last_name=fake.last_name())
            users.append(user)
        self.stdout.write(self.style.SUCCESS(f'Создано {users_count} пользователей'))
        self.stdout.write('Создание сборов...')
        collects = []
        occasions = ['birthday', 'wedding', 'other']

        for _ in range(collects_count):
            author = random.choice(users)
            end_date = timezone.now() + timedelta(days=random.randint(1, 365))
            collect = Collect.objects.create(
                author=author,
                title=fake.sentence(nb_words=4),
                occasion=random.choice(occasions),
                description=fake.text(max_nb_chars=500),
                target_amount=Decimal(str(random.randint(1000, 100000))),
                end_date=end_date)
            collects.append(collect)
        self.stdout.write(self.style.SUCCESS(f'Создано {collects_count} сборов'))
        self.stdout.write('Создание платежей...')

        for _ in range(payments_count):
            collect = random.choice(collects)
            donor = random.choice(users)
            Payment.objects.create(
                collect=collect,
                donor=donor,
                amount=Decimal(str(random.randint(10, 10000))))
        self.stdout.write(self.style.SUCCESS(f'Создано {payments_count} платежей'))
        self.stdout.write(self.style.SUCCESS('Генерация данных завершена!'))