from django.shortcuts import get_object_or_404, render

from .models import Prova


def prova_lista(request):
    provas = Prova.objects.all()
    contexto = {
        'provas': provas,
        'total': provas.count(),
        'abertas': provas.filter(status=Prova.Status.ABERTA).count(),
        'andamento': provas.filter(status=Prova.Status.ANDAMENTO).count(),
        'ciclismo': provas.filter(modalidade=Prova.Modalidade.CICLISMO).count(),
        'atletismo': provas.filter(modalidade=Prova.Modalidade.ATLETISMO).count(),
    }
    return render(request, 'provas/lista.html', contexto)


def prova_detalhe(request, pk):
    prova = get_object_or_404(Prova, pk=pk)
    resultados = prova.resultados.select_related('atleta__equipe')
    contexto = {
        'prova': prova,
        'resultados': resultados,
        'participantes': resultados.count(),
    }
    return render(request, 'provas/detalhe.html', contexto)


def prova_form(request):
    # Por enquanto só mostra o formulário; salvar de verdade fica para os próximos itens.
    return render(request, 'provas/form.html')