from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("search/", views.search_and_add, name="search_and_add"),
    path("book/<int:book_id>/", views.book_detail, name="book_detail"),
    path("book/<int:book_id>/export.md", views.export_book_markdown, name="export_book_markdown"),
    path("post/<int:entry_id>/", views.public_post, name="public_post"),
]
