from django.contrib import admin, messages
from django.urls import path
from django.shortcuts import render, redirect
from django.template.response import TemplateResponse

from .models import Article, Category, ArticleMedia


class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "author", "status", "published_at", "is_featured")
    list_filter = ("status", "category", "is_featured", "published_at")
    search_fields = ("title", "excerpt", "content")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    change_list_template = "admin/blog/article/change_list.html"  # Adds the + Create Post button

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("create-post/", self.admin_site.admin_view(self.create_post_view), name="blog-create-post"),
        ]
        return custom_urls + urls

    def create_post_view(self, request):
        """CANAL+ style create post UI (Facebook-like)."""
        if request.method == "POST":
            title = request.POST.get("title", "").strip()
            content = request.POST.get("content", "").strip()
            status = request.POST.get("status", "draft")
            category_id = request.POST.get("category")

            category = None
            if category_id:
                try:
                    category = Category.objects.get(id=int(category_id))
                except:
                    category = None

            # Must have at least some content OR a file
            if not title and not content and not request.FILES.getlist("media"):
                messages.error(request, "Veuillez saisir un titre, du contenu, ou ajouter un média.")
                return redirect("admin:blog-create-post")

            article = Article.objects.create(
                title=title or "Sans titre",
                content=content,
                category=category,
                author=request.user,
                status=status,
            )

            # Save uploaded files
            for f in request.FILES.getlist("media"):
                ArticleMedia.objects.create(article=article, file=f)

            messages.success(request, "Article publié avec succès.")
            return redirect("admin:blog_article_changelist")

        # GET request — render UI
        categories = Category.objects.all()
        context = {
            **self.admin_site.each_context(request),
            "title": "Créer un article — Club Rendement+",
            "categories": categories,
        }
        return TemplateResponse(request, "admin/blog/create_post.html", context)


admin.site.register(Article, ArticleAdmin)
admin.site.register(Category)
admin.site.register(ArticleMedia)
