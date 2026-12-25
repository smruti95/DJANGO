from django.conf import settings
from elasticsearch import Elasticsearch, exceptions

USER_INDEX = "users"


def get_es_client() -> Elasticsearch:
    """Return an Elasticsearch client configured from Django settings."""
    return Elasticsearch(settings.ELASTICSEARCH_URL)


def ensure_user_index():
    """Create the users index with explicit mappings if it does not exist."""
    es = get_es_client()
    if not es.indices.exists(index=USER_INDEX):
        es.indices.create(
            index=USER_INDEX,
            mappings={
                "properties": {
                    "id": {"type": "integer"},
                    "username": {"type": "text"},
                    "first_name": {"type": "text"},
                    "last_name": {"type": "text"},
                    "email": {"type": "text"},
                }
            },
        )


def index_user(user):
    """Index or update a Django User document in Elasticsearch."""
    ensure_user_index()
    es = get_es_client()
    es.index(
        index=USER_INDEX,
        id=user.id,
        document={
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
        },
    )


def delete_user(user_id: int):
    """Remove a User document from Elasticsearch."""
    es = get_es_client()
    try:
        es.delete(index=USER_INDEX, id=user_id)
    except exceptions.NotFoundError:
        pass


def search_users(query: str) -> list[dict]:
    """Search users across username, first_name, last_name, and email."""
    if not query:
        return []

    ensure_user_index()
    es = get_es_client()
    fields = ["username", "first_name", "last_name", "email"]
    response = es.search(
        index=USER_INDEX,
        query={
            "bool": {
                "should": [
                    {
                        "multi_match": {
                            "query": query,
                            "fields": fields,
                            "type": "phrase_prefix",
                        }
                    },
                    {
                        "multi_match": {
                            "query": query,
                            "fields": fields,
                            "fuzziness": "AUTO",
                        }
                    },
                ],
                "minimum_should_match": 1,
            }
        },
    )
    return [hit["_source"] for hit in response["hits"]["hits"]]
