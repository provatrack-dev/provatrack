from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from atletas.models import Atleta
from provas.models import Prova

from .forms import ResultadoForm
from .models import Resultado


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
    else:
        form = ResultadoForm(instance=resultado)
    return render(request, 'resultados/form.html', {'form': form, 'resultado': resultado})


# valor do filtro (?modalidade=) -> classe CSS da tag de modalidade
MODALIDADES_RANKING = {'ciclismo': 'cic', 'atletismo': 'atl'}


def ranking_geral(request):
    modalidade = request.GET.get('modalidade', '')
    if modalidade not in MODALIDADES_RANKING:
        modalidade = ''  # valor inválido ou vazio = ranking geral

    # Soma os pontos e conta as provas de cada atleta; quem não tem resultado fica de fora.
    atletas = (
        Atleta.objects.select_related('equipe')
        .annotate(total_pontos=Sum('resultados__pontos'), total_provas=Count('resultados'))
        .filter(total_provas__gt=0)
        .order_by('-total_pontos', 'nome')
    )
    total_atletas = atletas.count()
    if modalidade:
        atletas = atletas.filter(modalidade=modalidade)
    atletas = list(atletas)

    maior = atletas[0].total_pontos if atletas else 0
    ranking = []
    for posicao, atleta in enumerate(atletas, start=1):
        ranking.append({
            'pos': posicao,
            'iniciais': atleta.iniciais,
            'nome': atleta.nome,
            'equipe': atleta.equipe.nome if atleta.equipe else '',
            'modalidade': MODALIDADES_RANKING[atleta.modalidade],
            'modalidade_nome': atleta.get_modalidade_display(),
            'provas': atleta.total_provas,
            'pontos': atleta.total_pontos,
            'barra': round(atleta.total_pontos * 100 / maior) if maior else 0,
        })

    # Pódio na ordem do protótipo: 2º, 1º e 3º (o 1º fica no meio e maior)
    podio = []
    for indice, cor, classe in [(1, '#98a2b3', ''), (0, '#FF6B35', 'primeiro'), (2, '#b97a4b', '')]:
        if indice < len(ranking):
            podio.append({'item': ranking[indice], 'cor': cor, 'classe': classe})

    contexto = {
        'ranking': ranking,
        'podio': podio,
        'total_atletas': total_atletas,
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