from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from atletas.models import Atleta
from provas.models import Prova

from .forms import ResultadoForm
from .models import Resultado
from .ranking import MODALIDADES_RANKING, calcular_ranking


def resultado_lista(request):
    provas = Prova.objects.all()
    prova_id = request.GET.get('prova', '')
    prova = None
    if prova_id.isdigit():
        prova = provas.filter(pk=prova_id).first()
    if prova is None:
        # Sem ?prova= (ou id inválido): a prova mais recente que já tem resultados.
        prova = provas.filter(resultados__isnull=False).distinct().first() or provas.first()

    resultados = []
    if prova:
        resultados = list(prova.resultados.select_related('atleta__equipe'))
    contexto = {
        'provas_opcoes': provas,
        'prova': prova,
        'resultados': resultados,
        'participantes': len(resultados),
        'vencedor': resultados[0].atleta.nome if resultados else '—',
        'melhor_tempo': Resultado.formatar_tempo(min(r.tempo for r in resultados)) if resultados else '—',
    }
    return render(request, 'resultados/lista.html', contexto)


def _voltar_para_lista(resultado):
    # Depois de salvar, volta para a lista já na prova do resultado.
    return redirect(f"{reverse('resultados:lista')}?prova={resultado.prova_id}")


@login_required
def resultado_form(request):
    if request.method == 'POST':
        form = ResultadoForm(request.POST)
        if form.is_valid():
            resultado = form.save()
            messages.success(request, 'Resultado lançado com sucesso!')
            return _voltar_para_lista(resultado)
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = ResultadoForm()
    return render(request, 'resultados/form.html', {'form': form})


@login_required
def resultado_editar(request, pk):
    resultado = get_object_or_404(Resultado, pk=pk)
    if request.method == 'POST':
        form = ResultadoForm(request.POST, instance=resultado)
        if form.is_valid():
            resultado = form.save()
            messages.success(request, 'Resultado atualizado com sucesso!')
            return _voltar_para_lista(resultado)
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = ResultadoForm(instance=resultado)
    return render(request, 'resultados/form.html', {'form': form, 'resultado': resultado})


def ranking_geral(request):
    modalidade = request.GET.get('modalidade', '')
    if modalidade not in MODALIDADES_RANKING:
        modalidade = ''  # valor inválido ou vazio = ranking geral

    ranking = calcular_ranking(modalidade)
    # Pódio na ordem do protótipo: 2º, 1º e 3º (o 1º fica no meio e maior)
    podio = []
    for indice, cor, classe in [(1, '#98a2b3', ''), (0, '#FF6B35', 'primeiro'), (2, '#b97a4b', '')]:
        if indice < len(ranking):
            podio.append({'item': ranking[indice], 'cor': cor, 'classe': classe})

    contexto = {
        'ranking': ranking,
        'podio': podio,
        'total_atletas': Atleta.objects.filter(resultados__isnull=False).distinct().count(),
        'modalidade': modalidade,
    }
    return render(request, 'resultados/ranking.html', contexto)


@login_required
def resultado_excluir(request, pk):
    resultado = get_object_or_404(Resultado, pk=pk)
    if request.method == 'POST':
        prova_id = resultado.prova_id
        resultado.delete()
        messages.success(request, 'Resultado excluído com sucesso!')
        return redirect(f"{reverse('resultados:lista')}?prova={prova_id}")
    return render(request, 'resultados/confirmar_exclusao.html', {'resultado': resultado})