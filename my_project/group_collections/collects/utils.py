from django.core.mail import send_mail
from django.conf import settings


def send_collect_created_email(collect):
    subject = f'Сбор "{collect.title}" успешно создан'
    message = f'''
    Здравствуйте, {collect.author.username}!

    Ваш сбор "{collect.title}" успешно создан.

    Целевая сумма: {collect.target_amount} руб.
    Дата завершения: {collect.end_date.strftime('%d.%m.%Y %H:%M')}

    Удачи в сборе средств!
    '''

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [collect.author.email],
        fail_silently=False,
    )


def send_payment_created_email(payment):
    subject = f'Платеж на сумму {payment.amount} руб. успешно отправлен'
    message = f'''
    Здравствуйте, {payment.donor.username}!

    Ваш платеж на сумму {payment.amount} руб. успешно отправлен в сбор "{payment.collect.title}".

    Спасибо за ваш вклад!
    '''

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [payment.donor.email],
        fail_silently=False,
    )