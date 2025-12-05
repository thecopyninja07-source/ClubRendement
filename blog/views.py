from django.views.generic import ListView, DetailView
from django.db.models import Q
from .models import Article, Category

class JournalListView(ListView):
    template_name = "blog/journal_list.html"
    model = Article
    context_object_name = "articles"
    paginate_by = 12

    def get_queryset(self):
        qs = Article.objects.filter(status="published")
        q = self.request.GET.get("q")
        category = self.request.GET.get("category")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(excerpt__icontains=q) | Q(content__icontains=q))
        if category:
            qs = qs.filter(category__slug=category)
        return qs.select_related("author", "category").prefetch_related("media").order_by("-published_at")
        
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.all()
        return ctx


class ArticleDetailView(DetailView):
    model = Article
    template_name = "blog/article_detail.html"
    context_object_name = "article"

    def get_queryset(self):
        return Article.objects.filter(status="published").select_related("author", "category").prefetch_related("media")

class GlossaryListView(ListView):
    template_name = "blog/glossary_list.html"
    model = Article
    context_object_name = "entries"
    paginate_by = 50

    def get_queryset(self):
        # For simplicity, use articles tagged/category 'lexique' or filter by a special flag in future
        return Article.objects.filter(status="published", category__name__icontains="lexique").order_by("-published_at")
