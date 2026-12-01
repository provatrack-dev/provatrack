from django.db.models import Count
from django.shortcuts import render

from .models import Equipe


def equipe_lista(request):
    equipes = Equipe.objects.annotate(qtd_atletas=Count('atletas'))
    contexto = {
        'equipes': equipes,
        'mostrando': equipes.count(),
        'total': equipes.count(),
    }
    return render(request, 'equipes/lista.html', contexto)


def equipe_form(request):
    # Por enquanto só mostra o formulário; salvar de verdade fica para os próximos itens.
    return render(request, 'equipes/form.html')