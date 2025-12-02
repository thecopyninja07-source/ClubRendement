from django.db import models
from django.contrib.auth.models import User

class InvestorProfile(models.Model):
    # ===== USER LINK =====
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='investor_profile',
        verbose_name="Utilisateur"
    )
    
    # ===== PERSONAL INFORMATION =====
    profile_photo = models.ImageField(
        upload_to='investor_photos/',
        null=True,
        blank=True,
        verbose_name="Photo de profil"
    )
    
    phone = models.CharField(
        max_length=20,
        verbose_name="Téléphone/WhatsApp",
        unique=True,
        help_text="Ex. +216 28 123 456"
    )
    
    # Country choices
    COUNTRY_CHOICES = [
        ('TN', 'Tunisie'),
        ('FR', 'France'),
        ('DE', 'Allemagne'),
        ('QA', 'Qatar'),
        ('CA', 'Canada'),
        ('OTHER', 'Autre pays'),
    ]
    
    country = models.CharField(
        max_length=10,
        choices=COUNTRY_CHOICES,
        default='TN',
        verbose_name="Pays de résidence"
    )
    
    years_abroad = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Années à l'étranger",
        help_text="Seulement si vous résidez hors Tunisie"
    )
    
    # ===== INVESTMENT PREFERENCES (From your PDF) =====
    
    # Investment type (Page 20)
    INVESTMENT_TYPES = [
        ('rental_apartment', 'Appartement à louer (rendement locatif)'),
        ('residential_block', 'Petit immeuble ou bloc résidentiel'),
        ('tourist', 'Bien touristique / saisonnier (Airbnb, etc.)'),
        ('mixed', 'Investissement mixte ou à étudier'),
    ]
    
    investment_type = models.CharField(
        max_length=20,
        choices=INVESTMENT_TYPES,
        default='rental_apartment',
        verbose_name="Type d'investissement visé"
    )
    
    # Budget (Page 20)
    BUDGET_BRACKETS = [
        ('<200k', '< 200 000 TND'),
        ('200k_300k', '200 000 – 300 000 TND'),
        ('300k_500k', '300 000 – 500 000 TND'),
        ('>500k', '> 500 000 TND'),
    ]
    
    budget = models.CharField(
        max_length=10,
        choices=BUDGET_BRACKETS,
        default='<200k',
        verbose_name="Montant total d'investissement visé"
    )
    
    # Property preference (Page 21)
    PROPERTY_PREFERENCE = [
        ('new', 'Bien neuf (promoteur)'),
        ('old', 'Bien ancien / revente'),
        ('both', 'Ouvert aux deux selon l’opportunité'),
    ]
    
    property_preference = models.CharField(
        max_length=10,
        choices=PROPERTY_PREFERENCE,
        default='both',
        verbose_name="Préférence de bien"
    )
    
    # Zone (Page 21)
    ZONE_CHOICES = [
        ('grand_tunis', 'Grand Tunis (Lac, Marsa, Ennasr, Ariana…)'),
        ('cap_bon', 'Cap Bon (Nabeul, Hammamet…)'),
        ('sahel', 'Sahel (Sousse, Monastir…)'),
        ('other', 'Autre région / à discuter ensemble'),
    ]
    
    zone = models.CharField(
        max_length=20,
        choices=ZONE_CHOICES,
        default='grand_tunis',
        verbose_name="Zone d'investissement souhaitée"
    )
    
    # Additional notes (Page 21)
    notes = models.TextField(
        blank=True,
        verbose_name="Message libre",
        help_text="Ex. Je vis à Paris, je viens souvent en été, j'aimerais investir à distance…"
    )
    
    # ===== ADMIN TRACKING (From your PDF pipeline) =====
    
    # Status pipeline (Page 38)
    STATUS_CHOICES = [
        ('profile_received', 'Profil reçu'),
        ('to_contact', 'À contacter'),
        ('meeting_scheduled', 'RDV planifié'),
        ('diagnosis_done', 'Diagnostic réalisé'),
        ('proposal_sent', 'Proposition envoyée'),
        ('negotiation', 'Négociation'),
        ('completed', 'Concrétisé'),
        ('lost', 'Perdu'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='profile_received',
        verbose_name="Statut"
    )
    
    # Priority (Page 39)
    priority = models.CharField(
        max_length=10,
        choices=[('low', 'Basse'), ('normal', 'Normale'), ('high', 'Haute')],
        default='normal',
        verbose_name="Priorité"
    )
    
    # ===== TIMESTAMPS =====
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Investisseur: {self.user.email}"
    
    def get_full_name(self):
        """Get user's full name"""
        return self.user.get_full_name()
    
    class Meta:
        verbose_name = "Profil Investisseur"
        verbose_name_plural = "Profils Investisseurs"
        ordering = ['-created_at']