from django.urls import path
from .views import user_autocomplete_view, user_search_view

urlpatterns = [
    path("", user_search_view, name="user_search"),
    path("autocomplete/", user_autocomplete_view, name="user_autocomplete"),
]
