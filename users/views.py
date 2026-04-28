from django.shortcuts import render, redirect
from django.views import View
from .forms import SignupForm, LoginForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


class SignupView(View):
    def get(self, request):
        form = SignupForm()
        return render(request, "signup.html", {"form":form})
    
    def post(self, request):
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            raw_password = form.cleaned_data.get("password")
            user.set_password(raw_password)
            user.save()
            return redirect("login")
        
        return render(request, "signup.html", {"form":form})
    

class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect("home")
        form = LoginForm()
        return render(request, "login.html", {"form": form})
    
    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f"Xush kelibsiz, {user.username}!")
                return redirect("home")
            else:
                messages.error(request, "Username yoki parol xato!") 
        
        return render(request, "login.html", {"form": form})
    

def logout_view(request):
    logout(request)
    return redirect("login")
    return redirect('home')