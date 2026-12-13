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

@login_required
def note_list(request):
    if request.method == "POST":
        Note.objects.create(owner=request.user, title=request.POST["title"], text=request.POST["text"])
        return redirect("notes")
    query = request.GET.get("q", "")

    #Flaw 3: user input is put straight into SQL
    sql = f"SELECT id, title FROM notes.note WHERE owner_id = {request.user.id} AND title LIKE '%{query}%'"
    with connection.cursor() as cursor:
        cursor.execute(sql)
        notes = [{"id": row[0], "title": row[1]} for row in cursor.fetchall()]
    #Fix 3
    #notes = Note.objects.filter(owner=request.user, title__icontains=query)
    return render(request, "notes/notes.html", {"notes": notes, "query": query})

@login_required
def note_detail(request, note_id):
    #Flaw 1: the owner is not checked
    note = get_object_or_404(Note, pk=note_id)
    #Fix 1
    #note = get_object_or_404(Note, pk=note_id, owner=request.user)
    return render(request, "notes/note.html", {"note": note})