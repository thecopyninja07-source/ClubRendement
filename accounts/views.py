from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from .forms import InvestorRegistrationForm
from django.views.decorators.csrf import csrf_exempt
@csrf_exempt 

def register_investor(request):
    if request.method == 'POST':
        form = InvestorRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            
            # Auto-login the user (optional)
            # login(request, user)
            
            # Success message
            messages.success(
                request, 
                "✅ Inscription réussie! Votre profil a été créé. "
                "Un conseiller vous contactera sous 24h."
            )
            
            # Redirect to success page or home
            return redirect('registration_success')
    else:
        form = InvestorRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

def registration_success(request):
    return render(request, 'accounts/registration_success.html')



# accounts/views.py - À LA FIN DU FICHIER

def home_view(request):
    """Vue pour la page d'accueil (landing page)"""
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
        'articles': [
            {
                'date': '15 Novembre 2024',
                'title': 'Les 5 erreurs à éviter pour son premier investissement immobilier',
                'excerpt': 'Découvrez les pièges les plus courants que rencontrent les nouveaux investisseurs et comment les éviter.'
            },
            {
                'date': '8 Novembre 2024',
                'title': 'Immobilier en Tunisie 2025: tendances et opportunités',
                'excerpt': 'Notre analyse exclusive des quartiers prometteurs et des rendements attendus pour l\'année prochaine.'
            },
            {
                'date': '1 Novembre 2024',
                'title': 'Leverage bancaire: bon ou mauvais plan pour l\'investisseur?',
                'excerpt': 'Tout ce que vous devez savoir sur le crédit immobilier pour maximiser votre rendement.'
            }
        ]
    }
    return render(request, 'home.html', context)