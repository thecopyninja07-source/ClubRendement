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

    # ===== RENDEZ-VOUS FIELDS =====
    appointment_datetime = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date et heure du RDV",
        help_text="Date et heure du rendez-vous planifié"
    )
    
    appointment_duration = models.IntegerField(
        default=45,  # 🔥 CHANGED TO 45 MINUTES
        verbose_name="Durée du RDV (minutes)",
        help_text="Durée en minutes (30, 45, 60)"
    )
    
    APPOINTMENT_STATUS = [
        ('not_scheduled', '📅 Non planifié'),
        ('scheduled', '📝 RDV planifié'),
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
    
    appointment_confirmed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="RDV confirmé le"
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
    
    # ===== APPOINTMENT METHODS =====
    
    def get_appointment_end_time(self):
        """Calcule l'heure de fin du RDV"""
        if self.appointment_datetime:
            return self.appointment_datetime + timedelta(minutes=self.appointment_duration)
        return None
    
    def has_appointment_conflict(self, other_investor):
        """
        Vérifie si ce RDV entre en conflit avec un autre investisseur
        (45 minutes de pause nécessaire)
        """
        if not self.appointment_datetime or not other_investor.appointment_datetime:
            return False
        
        # Fenêtre interdite: 45min avant + durée RDV + 45min après
        buffer = 45
        my_start = self.appointment_datetime - timedelta(minutes=buffer)
        my_end = self.get_appointment_end_time() + timedelta(minutes=buffer)
        
        other_start = other_investor.appointment_datetime
        other_end = other_investor.get_appointment_end_time()
        
        # Vérifie le chevauchement
        return (my_start <= other_end and my_end >= other_start)
    
    def get_appointments_today(self):
        """Retourne tous les RDV prévus aujourd'hui"""
        today = timezone.now().date()
        
        return InvestorProfile.objects.filter(
            appointment_datetime__date=today,
            appointment_status__in=['scheduled', 'confirmed']
        ).exclude(id=self.id)
    
    def is_appointment_upcoming(self):
        """Vérifie si le RDV est à venir"""
        if not self.appointment_datetime:
            return False
        
        now = timezone.now()
        is_future = self.appointment_datetime > now
        is_active = self.appointment_status in ['scheduled', 'confirmed']
        
        return is_future and is_active
    
    def appointment_time_display(self):
        """Affiche la date/heure du RDV de façon lisible"""
        if not self.appointment_datetime:
            return "Aucun RDV planifié"
        
        days_fr = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
        months_fr = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin',
                    'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
        
        dt = self.appointment_datetime
        day_name = days_fr[dt.weekday()]
        return f"{day_name} {dt.day} {months_fr[dt.month-1]} à {dt.strftime('%H:%M')}"
    
    def save(self, *args, **kwargs):
        """
        Override save method to:
        1. Auto-confirm appointments when datetime is set
        2. Auto-complete appointments 45 minutes after end time
        """
        # AUTO-CONFIRM: When appointment datetime is set
        if self.appointment_datetime and self.appointment_status == 'scheduled':
            self.appointment_status = 'confirmed'
            if not self.appointment_confirmed_at:
                self.appointment_confirmed_at = timezone.now()
        
        # AUTO-COMPLETE: 45 minutes after appointment end time
        if self.appointment_datetime and self.appointment_status in ['scheduled', 'confirmed']:
            appointment_end = self.get_appointment_end_time()
            if appointment_end:
                # Add 45 minutes buffer
                completion_time = appointment_end + timedelta(minutes=45)
                if timezone.now() >= completion_time:
                    self.appointment_status = 'completed'
                    if not self.appointment_completed_at:
                        self.appointment_completed_at = timezone.now()
        
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name = "Profil Investisseur"
        verbose_name_plural = "Profils Investisseurs"
        ordering = ['-created_at']