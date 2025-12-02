from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from .forms import InvestorRegistrationForm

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