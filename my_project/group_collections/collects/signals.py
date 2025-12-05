from django.db.models.signals import pre_delete, pre_save
from django.dispatch import receiver
from collects.models import Collect
import os


@receiver(pre_delete, sender=Collect)
def delete_collect_image(sender, instance, **kwargs):
    if instance.cover_image:
        if os.path.isfile(instance.cover_image.path):
            os.remove(instance.cover_image.path)


@receiver(pre_save, sender=Collect)
def delete_old_image_on_update(sender, instance, **kwargs):
    if not instance.pk:
        return

    try:
        old_instance = Collect.objects.get(pk=instance.pk)
    except Collect.DoesNotExist:
        return

    if old_instance.cover_image and old_instance.cover_image != instance.cover_image:
        if os.path.isfile(old_instance.cover_image.path):
            os.remove(old_instance.cover_image.path)