from django.contrib import admin
from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from .models import Article, Category, ArticleMedia, GlossaryEntry
from django import forms

# Custom form for creating posts
class ArticleAdminForm(forms.ModelForm):
    emotion = forms.ChoiceField(
        choices=[
            ('', '-- choisir --'),
            ('🔥', '🔥 Motivation'),
            ('😎', '😎 Confiance'),
            ('⚡', '⚡ Boost'),
        ],
        required=False,
        label='Émotion'
    )
    
    class Meta:
        model = Article
        fields = ['title', 'excerpt', 'content', 'category', 'cover', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'cr-input', 'placeholder': 'Titre du post'}),
            'excerpt': forms.TextInput(attrs={'class': 'cr-input', 'placeholder': 'Petit résumé du post'}),
            'content': forms.Textarea(attrs={'class': 'cr-textarea', 'placeholder': 'Écrivez votre post ici...', 'rows': 10}),
            'category': forms.Select(attrs={'class': 'cr-select'}),
            'status': forms.Select(attrs={'class': 'cr-select'}),
        }

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    # CORRECT PATHS:
    change_form_template = "admin/blog/article/change_form.html"  # singular "article"
    add_form_template = "admin/blog/create_post.html"
    
    form = ArticleAdminForm
    list_display = ['title', 'category', 'status', 'author', 'published_at']
    list_filter = ['status', 'category', 'is_featured']
    search_fields = ['title', 'content']
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('create-post/', self.admin_site.admin_view(self.create_post_view), name='blog-create-post'),
        ]
        return custom_urls + urls
    
    def create_post_view(self, request):
        """Custom view for creating posts with our form"""
        categories = Category.objects.all()
        
        if request.method == 'POST':
            try:
                # Create article from POST data
                article = Article()
                article.title = request.POST.get('title', '').strip()
                
                if not article.title:
                    messages.error(request, "Le titre est obligatoire!")
                    return render(request, 'admin/blog/create_post.html', {
                        **self.admin_site.each_context(request),
                        'categories': categories,
                        'title': 'Créer un article',
                        'error': 'Le titre est obligatoire'
                    })
                
                article.excerpt = request.POST.get('excerpt', '')
                article.content = request.POST.get('content', '')
                article.author = request.user
                article.status = request.POST.get('status', 'draft')
                
                # Set published_at if status is published
                if article.status == 'published':
                    article.published_at = timezone.now()
                
                # Handle category
                category_id = request.POST.get('category')
                if category_id:
                    try:
                        article.category = Category.objects.get(id=category_id)
                    except (Category.DoesNotExist, ValueError):
                        pass
                
                # Handle emotion (store in seo_title)
                emotion = request.POST.get('emotion', '')
                if emotion:
                    article.seo_title = f"{emotion} {article.title}"
                else:
                    article.seo_title = article.title
                
                # Generate slug if not provided
                if not article.slug:
                    from django.utils.text import slugify
                    base_slug = slugify(article.title)[:200]
                    slug = base_slug
                    i = 1
                    while Article.objects.filter(slug=slug).exists():
                        slug = f"{base_slug}-{i}"
                        i += 1
                    article.slug = slug
                
                # Save the article first to get an ID
                article.save()
                
                # Handle cover image
                if request.FILES.get('cover'):
                    article.cover = request.FILES['cover']
                    article.save()  # Save again to update cover
                
                # Handle media files
                media_files = request.FILES.getlist('media_files')
                for i, file in enumerate(media_files):
                    is_image = file.content_type.startswith('image') if file.content_type else False
                    ArticleMedia.objects.create(
                        article=article,
                        file=file,
                        is_image=is_image,
                        position=i,
                        caption=f"Media {i+1}"
                    )
                
                messages.success(request, f"✅ Article '{article.title}' créé avec succès!")
                return redirect('admin:blog_article_changelist')
                
            except Exception as e:
                messages.error(request, f"❌ Erreur: {str(e)}")
                print(f"Error creating article: {e}")
        
        # GET request - show the form
        context = {
            **self.admin_site.each_context(request),
            'categories': categories,
            'title': 'Créer un article',
            'has_permission': True,
        }
        return render(request, 'admin/blog/create_post.html', context)
    
    def add_view(self, request, form_url='', extra_context=None):
        """Override the default add_view to redirect to our custom view"""
        return redirect('admin:blog-create-post')
    
    def save_model(self, request, obj, form, change):
        """Handle save from Django admin form (for regular admin edits)"""
        if not change:  # If creating new
            obj.author = request.user
        
        # Handle emotion field from form
        if 'emotion' in form.cleaned_data and form.cleaned_data['emotion']:
            emotion = form.cleaned_data['emotion']
            if emotion and not obj.seo_title.startswith(emotion):
                obj.seo_title = f"{emotion} {obj.title}"
        
        if obj.status == 'published' and not obj.published_at:
            obj.published_at = timezone.now()
        
        super().save_model(request, obj, form, change)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ['name']}

@admin.register(GlossaryEntry)
class GlossaryEntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'order']
    prepopulated_fields = {'slug': ['title']}

@admin.register(ArticleMedia)
class ArticleMediaAdmin(admin.ModelAdmin):
    list_display = ['article', 'file', 'is_image', 'position']
    list_filter = ['is_image']