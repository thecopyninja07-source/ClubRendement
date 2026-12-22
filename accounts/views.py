# accounts/views.py - VERSION CORRIGÉE COMPLÈTE
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import urllib.parse
from .forms import InvestorRegistrationForm
from .models import InvestorProfile
from blog.models import Article

# ===== USER REGISTRATION =====

@csrf_exempt
def register_investor(request):
    """Inscription qui redirige vers Calendly"""
    if request.method == 'POST':
        form = InvestorRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # Sauvegarde l'utilisateur (crée aussi InvestorProfile)
            user = form.save()
            
            # Récupère le profil créé par le formulaire
            investor_profile = InvestorProfile.objects.get(user=user)
            
            # ✅ REDIRECTION VERS CALENDLY
            return redirect('calendly_scheduling', investor_id=investor_profile.id)
    else:
        form = InvestorRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def calendly_scheduling(request, investor_id):
    """Page Calendly après inscription"""
    investor = get_object_or_404(InvestorProfile, id=investor_id)
    user = investor.user
    
    # Nom complet
    full_name = f"{user.first_name} {user.last_name}".strip()
    if not full_name:
        full_name = user.email.split('@')[0]
    
    # ⚠️ REMPLACE CE LIEN PAR TON LIEN CALENDLY RÉEL
    calendly_base_url = "https://calendly.com/thecopyninja07"
    
    # Paramètres pour Calendly
    params = {
        'name': full_name,
        'email': user.email,
        'a1': f"Investisseur ID: {investor.id}",
        'a2': f"Budget: {investor.get_budget_display()}",
        'a3': f"Type: {investor.get_investment_type_display()}",
        'a4': f"Zone: {investor.get_zone_display()}",
        'a5': f"Pays: {investor.get_country_display()}",
        'a6': f"Téléphone: {investor.phone}"
    }
    
    # Création de l'URL
    query_string = urllib.parse.urlencode(params)
    calendly_url = f"{calendly_base_url}?{query_string}"
    
    # Sauvegarde dans la BD
    investor.calendly_link = calendly_url
    investor.appointment_status = 'scheduled'
    investor.appointment_scheduled_at = timezone.now()
    investor.save()
    
    context = {
        'investor': investor,
        'user': user,
        'full_name': full_name,
        'calendly_url': calendly_url,
    }
    
    return render(request, 'accounts/calendly_scheduling.html', context)


def registration_success(request, investor_id):
    """Page de confirmation (après Calendly)"""
    investor = get_object_or_404(InvestorProfile, id=investor_id)
    
    # ✅ MISE À JOUR DU STATUT QUAND ILS ARRIVENT SUR CETTE PAGE
    investor.appointment_status = 'confirmed'
    investor.status = 'meeting_scheduled'  # Avance dans le pipeline
    if not investor.appointment_scheduled_at:
        investor.appointment_scheduled_at = timezone.now()
    investor.save()
    
    context = {
        'user': investor.user,
        'investor': investor,
        'appointment_date': investor.appointment_scheduled_at,
    }
    
    return render(request, 'accounts/registration_success.html', context)


# ===== HOMEPAGE =====

def home_view(request):
    """Page d'accueil avec ARTICLES RÉELS du blog"""
    
    # GET REAL ARTICLES FROM BLOG
    try:
        # Get latest 3 published articles
        real_articles = Article.objects.filter(status='published').order_by('-published_at')[:3]
        
        # Format them for the template
        articles_list = []
        for article in real_articles:
            articles_list.append({
                'title': article.title,
                'excerpt': article.excerpt,
                'date': article.published_at.strftime('%d %B %Y') if article.published_at else 'Récent',
                'cover': article.cover,  # Pass the cover object directly
                'get_absolute_url': article.get_absolute_url(),
                'is_real': True,  # Flag to indicate real article
            })
        
        # Add fallback placeholders if less than 3 articles
        fallback_articles = [
            {
                'title': 'Les 5 erreurs à éviter pour son premier investissement immobilier',
                'excerpt': 'Découvrez les pièges les plus courants que rencontrent les nouveaux investisseurs et comment les éviter.',
                'date': '15 Novembre 2024',
                'cover': None,
                'get_absolute_url': '/journal/',
                'is_real': False,
            },
            {
                'title': 'Immobilier en Tunisie 2025: tendances et opportunités',
                'excerpt': 'Notre analyse exclusive des quartiers prometteurs et des rendements attendus pour l\'année prochaine.',
                'date': '8 Novembre 2024',
                'cover': None,
                'get_absolute_url': '/journal/',
                'is_real': False,
            },
            {
                'title': 'Leverage bancaire: bon ou mauvais plan pour l\'investisseur?',
                'excerpt': 'Tout ce que vous devez savoir sur le crédit immobilier pour maximiser votre rendement.',
                'date': '1 Novembre 2024',
                'cover': None,
                'get_absolute_url': '/journal/',
                'is_real': False,
            }
        ]
        
        # Combine real articles with fallbacks
        while len(articles_list) < 3:
            articles_list.append(fallback_articles[len(articles_list)])
            
    except Exception as e:
        # If there's any error, use fallback articles
        print(f"Error fetching articles: {e}")
        articles_list = [
            {
                'title': 'Les 5 erreurs à éviter pour son premier investissement immobilier',
                'excerpt': 'Découvrez les pièges les plus courants que rencontrent les nouveaux investisseurs et comment les éviter.',
                'date': '15 Novembre 2024',
                'cover': None,
                'get_absolute_url': '/journal/',
                'is_real': False,
            },
            {
                'title': 'Immobilier en Tunisie 2025: tendances et opportunités',
                'excerpt': 'Notre analyse exclusive des quartiers prometteurs et des rendements attendus pour l\'année prochaine.',
                'date': '8 Novembre 2024',
                'cover': None,
                'get_absolute_url': '/journal/',
                'is_real': False,
            },
            {
                'title': 'Leverage bancaire: bon ou mauvais plan pour l\'investisseur?',
                'excerpt': 'Tout ce que vous devez savoir sur le crédit immobilier pour maximiser votre rendement.',
                'date': '1 Novembre 2024',
                'cover': None,
                'get_absolute_url': '/journal/',
                'is_real': False,
            }
        ]
    
    context = {
        'problems': [
            {
                'title': 'Je ne sais pas par où commencer',
                'description': 'Trop d\'informations contradictoires, absence de feuille de route claire.'
            },
            {
                'title': 'J\'ai peur de me tromper',
                'description': 'Un mauvais investissement peut signifier des années d\'économies perdues.'
            },
            {
                'title': 'Je ne sais pas qui écouter',
                'description': 'Conseillers peu qualifiés, promoteurs douteux, informations biaisées.'
            },
            {
                'title': 'La complexité administrative',
                'description': 'Procédures opaques, paperasse interminable, risques juridiques.'
            },
            {
                'title': 'Le manque de temps',
                'description': 'Entre le travail et la famille, pas le temps de faire les recherches.'
            }
        ],
        'steps': [
            {
                'title': 'Diagnostic',
                'description': 'Analyse approfondie de votre profil investisseur, objectifs et contraintes.',
                'items': [
                    'Questionnaire détaillé de 45 min',
                    'Analyse financière complète',
                    'Définition des objectifs SMART'
                ]
            },
            {
                'title': 'Analyse',
                'description': 'Recherche et sélection des meilleures opportunités sur le marché.',
                'items': [
                    'Veille marché en temps réel',
                    'Due diligence technique et juridique',
                    'Négociation avec les promoteurs'
                ]
            },
            {
                'title': 'Action',
                'description': 'Accompagnement jusqu\'à la signature et au-delà pour sécuriser votre investissement.',
                'items': [
                    'Signature des actes notariés',
                    'Suivi gestion locative',
                    'Optimisation fiscale et patrimoniale'
                ]
            }
        ],
        # USE REAL ARTICLES
        'articles': articles_list
    }
    return render(request, 'home.html', context)


# ===== ADMIN CALENDLY =====

@user_passes_test(lambda u: u.is_authenticated and u.is_staff)
def generate_calendly_link(request, investor_id):
    """
    Generate Calendly link for an investor
    URL: /accounts/generate-calendly/<investor_id>/
    """
    try:
        investor = InvestorProfile.objects.get(id=investor_id)
        
        # ⚠️ REMPLACE PAR TON LIEN CALENDLY RÉEL
        base_url = "https://calendly.com/ton-entreprise/30min"
        
        # Préparer les données pour Calendly
        full_name = investor.user.get_full_name() or investor.user.email.split('@')[0]
        
        # Paramètres pour Calendly
        params = {
            'name': full_name,
            'email': investor.user.email,
            'a1': f"Investisseur ID: {investor.id}",
            'a2': f"Budget: {investor.get_budget_display()}",
            'a3': f"Type d'investissement: {investor.get_investment_type_display()}",
            'a4': f"Zone: {investor.get_zone_display()}",
            'a5': f"Pays: {investor.get_country_display()}",
        }
        
        # Créer l'URL Calendly
        query_string = urllib.parse.urlencode(params)
        link = f"{base_url}?{query_string}"
        
        # Mettre à jour le profil investisseur
        investor.calendly_link = link
        investor.appointment_status = 'scheduled'
        investor.appointment_scheduled_at = timezone.now()
        investor.save()
        
        # Réponse JSON pour l'admin
        return JsonResponse({
            'success': True,
            'link': link,
            'investor_name': full_name,
            'investor_email': investor.user.email,
            'message': f'Lien Calendly généré pour {full_name}'
        })
        
    except InvestorProfile.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Investisseur non trouvé'
        }, status=404)
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Erreur: {str(e)}'
        }, status=500)


@user_passes_test(lambda u: u.is_authenticated and u.is_staff)
def get_investor_calendly_info(request, investor_id):
    """
    Get Calendly info for an investor
    URL: /accounts/calendly-info/<investor_id>/
    """
    try:
        investor = InvestorProfile.objects.get(id=investor_id)
        
        data = {
            'has_calendly': bool(investor.calendly_link),
            'calendly_link': investor.calendly_link or '',
            'event_id': investor.calendly_event_id or '',
            'appointment_status': investor.appointment_status,
            'appointment_status_display': investor.get_appointment_status_display(),
            'scheduled_at': investor.appointment_scheduled_at.isoformat() if investor.appointment_scheduled_at else None,
            'investor_info': {
                'id': investor.id,
                'name': investor.user.get_full_name(),
                'email': investor.user.email,
                'phone': investor.phone,
                'budget': investor.get_budget_display(),
                'country': investor.get_country_display(),
            }
        }
        
        return JsonResponse({
            'success': True,
            'data': data
        })
        
    except InvestorProfile.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Investisseur non trouvé'
        }, status=404)



def notre_approche_view(request):
    return render(request, 'notre_approche.html')   

def communaute_view(request):
    return render(request, 'communaute.html')