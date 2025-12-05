from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from users.models import User


class Collect(models.Model):

    OCCASION_CHOICES = [
        ('birthday', 'День рождения'),
        ('wedding', 'Свадьба'),
        ('other', 'Другое'),
    ]

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='collects',
        verbose_name='Автор'
    )
    title = models.CharField('Название', max_length=200)
    occasion = models.CharField(
        'Повод',
        max_length=20,
        choices=OCCASION_CHOICES
    )
    description = models.TextField('Описание')
    target_amount = models.DecimalField(
        'Целевая сумма',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    cover_image = models.ImageField(
        'Обложка',
        upload_to='collects/',
        blank=True,
        null=True
    )
    end_date = models.DateTimeField('Дата окончания')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Сбор'
        verbose_name_plural = 'Сборы'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def clean(self):
        if self.end_date and self.end_date <= timezone.now():
            raise ValidationError({
                'end_date': 'Дата окончания должна быть в будущем'
            })

    @property
    def collected_amount(self):
        return self.payments.aggregate(
            total=models.Sum('amount')
        )['total'] or 0

    @property
    def contributors_count(self):
        return self.payments.values('donor').distinct().count()


class Payment(models.Model):

    collect = models.ForeignKey(
        Collect,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Сбор'
    )
    donor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Донор'
    )
    amount = models.DecimalField(
        'Сумма',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Платёж'
        verbose_name_plural = 'Платежи'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.donor.username} - {self.amount} руб.'
