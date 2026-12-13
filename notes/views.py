import logging
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LoginView
from django.db import connection
from django.shortcuts import get_object_or_404, redirect, render
from .models import Note

logger = logging.getLogger("notes")

def register(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("notes")
    return render(request, "notes/register.html", {"form": form})

class UserLogin(LoginView):
    template_name = "notes/login.html"