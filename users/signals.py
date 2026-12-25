import logging

from django.contrib.auth import get_user_model
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver
from elastic_transport import ConnectionError as ESConnectionError

from .es_client import delete_user, index_user

logger = logging.getLogger(__name__)
User = get_user_model()


@receiver(post_save, sender=User)
def sync_user_to_es(sender, instance, **kwargs):
    try:
        index_user(instance)
    except ESConnectionError:
        logger.warning("Elasticsearch is unreachable; skipped indexing user %s.", instance.username)


@receiver(post_delete, sender=User)
def remove_user_from_es(sender, instance, **kwargs):
    try:
        delete_user(instance.id)
    except ESConnectionError:
        logger.warning("Elasticsearch is unreachable; skipped deleting user %s.", instance.id)
