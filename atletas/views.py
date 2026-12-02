from django.shortcuts import render

from equipes.models import Equipe

from .models import Atleta

# Lista de exemplo do formulário (vira consulta ao banco no cadastro de atletas).
EQUIPES_FORM = ['Serra Pedal', 'Atletas do Oeste', 'Pedal Potiguar']


def atleta_lista(request):
    atletas = Atleta.objects.select_related('equipe')
    contexto = {
        'atletas': atletas,
        'mostrando': atletas.count(),
        'total': atletas.count(),
        'equipes': Equipe.objects.all(),
    }
    return render(request, 'atletas/lista.html', contexto)


def atleta_form(request):
    # Por enquanto só mostra o formulário; salvar de verdade fica para os próximos itens.
    return render(request, 'atletas/form.html', {'equipes': EQUIPES_FORM})