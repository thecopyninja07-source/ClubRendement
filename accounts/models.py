from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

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
        ('both', 'Ouvert aux deux selon l opportunité'),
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

    # ===== RENDEZ-VOUS CALENDLY =====
    calendly_link = models.URLField(
        max_length=500,
        blank=True,
        verbose_name="Lien Calendly",
        help_text="Lien de rendez-vous généré sur Calendly"
    )
    
    calendly_event_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="ID Événement Calendly",
        help_text="ID unique de l'événement Calendly (automatique)"
    )
    
    APPOINTMENT_STATUS = [
        ('not_scheduled', '📅 Non planifié'),
        ('scheduled', '📝 RDV planifié via Calendly'),
        ('confirmed', '✅ Confirmé'),
        ('completed', '🎯 Terminé'),
        ('cancelled', '❌ Annulé'),
        ('no_show', '👻 No Show'),
    ]
    
    appointment_status = models.CharField(
        max_length=20,
        choices=APPOINTMENT_STATUS,
        default='not_scheduled',
        verbose_name="Statut du RDV"
    )
    
    appointment_notes = models.TextField(
        blank=True,
        verbose_name="Notes du RDV",
        help_text="Notes spécifiques au rendez-vous"
    )
    
    appointment_scheduled_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="RDV planifié le"
    )
    
    appointment_completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="RDV terminé le"
    )
    
    # ===== TIMESTAMPS =====
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Investisseur: {self.user.email}"
    
    def get_full_name(self):
        """Get user's full name"""
        return self.user.get_full_name()
    
    def is_appointment_upcoming(self):
        """Vérifie si un RDV Calendly est prévu"""
        return self.appointment_status in ['scheduled', 'confirmed']
    
    def generate_calendly_link(self):
        """
        Génère un lien Calendly unique pour cet investisseur
        À appeler depuis l'admin ou un script
        """
        # Format: https://calendly.com/ton-entreprise/30min?name=John+Doe&email=john@email.com
        import urllib.parse
        
        base_url = "https://calendly.com/ton-entreprise/30min"
        params = {
            'name': self.user.get_full_name(),
            'email': self.user.email,
            'a1': f"Investisseur ID: {self.id}",
            'a2': f"Budget: {self.get_budget_display()}",
        }
        
        query_string = urllib.parse.urlencode(params)
        link = f"{base_url}?{query_string}"
        
        # Sauvegarde le lien
        self.calendly_link = link
        self.appointment_status = 'scheduled'
        self.appointment_scheduled_at = timezone.now()
        self.save()
        
        return link
    
    class Meta:
        verbose_name = "Profil Investisseur"
        verbose_name_plural = "Profils Investisseurs"
        ordering = ['-created_at']