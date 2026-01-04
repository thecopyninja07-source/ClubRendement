from django import forms

class ArticleSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Rechercher")
    category = forms.CharField(required=False, label="Catégorie")
