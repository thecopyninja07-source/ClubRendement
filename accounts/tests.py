from django.contrib.auth.models import AbstractUser
from django.db import models

class Investor(AbstractUser):
    # Personal Information
    profile_photo = models.ImageField(
        upload_to='investor_photos/',
        null=True,
        blank=True,
        verbose_name="Photo de profil"
    )
    phone = models.CharField(
        max_length=20,
        verbose_name="Téléphone",
        help_text="Format: +216 12 345 678"
    )
    
    # Location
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
    
    # Investment Preferences (from your PDF form)
    INVESTMENT_TYPES = [
        ('rental_apartment', 'Appartement à louer'),
        ('residential_block', 'Petit immeuble ou bloc résidentiel'),
        ('tourist', 'Bien touristique / saisonnier'),
        ('mixed', 'Investissement mixte ou à étudier'),
    ]
    
    investment_type = models.CharField(
        max_length=20,
        choices=INVESTMENT_TYPES,
        verbose_name="Type d'investissement"
    )
    
    # Budget brackets (from your PDF)
    BUDGET_BRACKETS = [
        ('<200k', '< 200 000 TND'),
        ('200k_300k', '200 000 – 300 000 TND'),
        ('300k_500k', '300 000 – 500 000 TND'),
        ('>500k', '> 500 000 TND'),
    ]
    
    budget = models.CharField(
        max_length=10,
        choices=BUDGET_BRACKETS,
        verbose_name="Budget d'investissement"
    )
    
    # Property preference (from your PDF)
    PROPERTY_PREFERENCE = [
        ('new', 'Bien neuf (promoteur)'),
        ('old', 'Bien ancien / revente'),
        ('both', 'Ouvert aux deux selon l’opportunité'),
    ]
    
    property_preference = models.CharField(
        max_length=10,
        choices=PROPERTY_PREFERENCE,
        verbose_name="Préférence de bien"
    )
    
    # Zone choices (from your PDF)
    ZONE_CHOICES = [
        ('grand_tunis', 'Grand Tunis (Lac, Marsa, Ennasr, Ariana…)'),
        ('cap_bon', 'Cap Bon (Nabeul, Hammamet…)'),
        ('sahel', 'Sahel (Sousse, Monastir…)'),
        ('other', 'Autre région / à discuter ensemble'),
    ]
    
    zone = models.CharField(
        max_length=20,
        choices=ZONE_CHOICES,
        verbose_name="Zone d'investissement souhaitée"
    )
    
    # Additional notes
    notes = models.TextField(
        blank=True,
        verbose_name="Notes supplémentaires",
        help_text="Précisions supplémentaires sur votre projet"
    )
    
    # Status tracking (for your admin dashboard)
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
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.get_full_name()} - {self.email}"
    
    class Meta:
        verbose_name = "Investisseur"
        verbose_name_plural = "Investisseurs"