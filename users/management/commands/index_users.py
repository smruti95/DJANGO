from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from elastic_transport import ConnectionError as ESConnectionError

from users.es_client import index_user

User = get_user_model()


class Command(BaseCommand):
    help = "Index all existing Django users into Elasticsearch."

    def handle(self, *args, **options):
        users = User.objects.all()
        try:
            for user in users:
                index_user(user)
        except ESConnectionError as exc:
            raise CommandError(
                "Could not connect to Elasticsearch at localhost:9200. "
                "Please start the Elasticsearch server first."
            ) from exc
        self.stdout.write(self.style.SUCCESS(f"Indexed {users.count()} user(s) into Elasticsearch."))
