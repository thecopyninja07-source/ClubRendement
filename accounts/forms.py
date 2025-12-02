from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import InvestorProfile

class InvestorRegistrationForm(UserCreationForm):
    # User fields
    email = forms.EmailField(
        required=True,
        label="Adresse e-mail",
        help_text="Ex. ahmed.bensalem@email.com"
    )
    
    first_name = forms.CharField(
        required=True,
        max_length=30,
        label="Prénom"
    )
    
    last_name = forms.CharField(
        required=True,
        max_length=30,
        label="Nom"
    )
    
    # InvestorProfile fields
    phone = forms.CharField(
        max_length=20,
        required=True,
        label="Téléphone/WhatsApp",
        help_text="Ex. +216 28 123 456"
    )
    
    country = forms.ChoiceField(
        choices=InvestorProfile.COUNTRY_CHOICES,
        initial='TN',
        label="Pays de résidence"
    )
    
    years_abroad = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=100,
        label="Années à l'étranger",
        help_text="Seulement si vous résidez hors Tunisie"
    )
    
    investment_type = forms.ChoiceField(
        choices=InvestorProfile.INVESTMENT_TYPES,
        label="Type d'investissement visé"
    )
    
    budget = forms.ChoiceField(
        choices=InvestorProfile.BUDGET_BRACKETS,
        label="Montant total d'investissement visé"
    )
    
    property_preference = forms.ChoiceField(
        choices=InvestorProfile.PROPERTY_PREFERENCE,
        label="Préférence de bien"
    )
    
    zone = forms.ChoiceField(
        choices=InvestorProfile.ZONE_CHOICES,
        label="Zone d'investissement souhaitée"
    )
    
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
        label="Message libre",
        help_text="Ex. Je vis à Paris, je viens souvent en été..."
    )
    
    profile_photo = forms.ImageField(
        required=False,
        label="Photo de profil"
    )
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password1', 'password2']
    
    # ===== VALIDATION =====
    
    def clean_email(self):
        """Ensure email is unique."""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError(
                "❌ Cet email est déjà utilisé. Utilisez une autre adresse."
            )
        return email
    
    def clean_phone(self):
        """Ensure phone is unique."""
        phone = self.cleaned_data.get('phone')
        
        # Clean phone: keep only digits
        import re
        clean_phone = re.sub(r'\D', '', phone)
        
        # Check if phone exists (full or partial match)
        existing = InvestorProfile.objects.filter(phone__contains=clean_phone)
        if existing.exists():
            raise ValidationError(
                "❌ Ce numéro de téléphone est déjà enregistré."
            )
        
        return phone
    
    def clean(self):
        """Validate years_abroad if not Tunisia."""
        cleaned_data = super().clean()
        
        country = cleaned_data.get('country')
        years_abroad = cleaned_data.get('years_abroad')
        
        if country != 'TN' and not years_abroad:
            raise ValidationError({
                'years_abroad': "Veuillez indiquer depuis combien d'années vous vivez à l'étranger."
            })
        
        return cleaned_data
    
    def save(self, commit=True):
        """Save with unique username."""
        user = super().save(commit=False)
        
        email = self.cleaned_data['email']
        base = email.split('@')[0]  # "alex" from "alex@gmail.com"
        username = base
        counter = 1
        
        # Generate unique username
        while User.objects.filter(username=username).exists():
            username = f"{base}_{counter}"
            counter += 1
        
        user.username = username
        user.email = email
        
        if commit:
            user.save()
            
            # Create InvestorProfile
            InvestorProfile.objects.create(
                user=user,
                phone=self.cleaned_data['phone'],
                country=self.cleaned_data['country'],
                years_abroad=self.cleaned_data.get('years_abroad'),
                investment_type=self.cleaned_data['investment_type'],
                budget=self.cleaned_data['budget'],
                property_preference=self.cleaned_data['property_preference'],
                zone=self.cleaned_data['zone'],
                notes=self.cleaned_data['notes'],
                profile_photo=self.cleaned_data.get('profile_photo')
            )
        
        return user