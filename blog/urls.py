from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path("", views.JournalListView.as_view(), name="journal_list"),
    path("glossaire/", views.GlossaryListView.as_view(), name="glossary_list"),
    path("article/<slug:slug>/", views.ArticleDetailView.as_view(), name="article_detail"),
]
