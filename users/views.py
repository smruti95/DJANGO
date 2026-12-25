from django.http import JsonResponse
from django.shortcuts import render
from elastic_transport import ConnectionError as ESConnectionError

from .es_client import search_users


def user_search_view(request):
    query = request.GET.get("q", "").strip()
    results = []
    error = None

    if query:
        try:
            results = search_users(query)
        except ESConnectionError:
            error = "Elasticsearch is not running or unreachable at localhost:9200."

    return render(
        request,
        "users/search.html",
        {"query": query, "results": results, "error": error},
    )


def user_autocomplete_view(request):
    query = request.GET.get("q", "").strip()
    if not query:
        return JsonResponse({"results": []})

    try:
        results = search_users(query)
        return JsonResponse({"results": results})
    except ESConnectionError:
        return JsonResponse(
            {"results": [], "error": "Elasticsearch is not running."},
            status=503,
        )
