from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from provas.models import Prova

from .forms import ResultadoForm
from .models import Resultado


# modalidade: 'cic' = Ciclismo, 'atl' = Atletismo
RANKING = [
    {'pos': 1, 'iniciais': 'LM', 'nome': 'Lucas Medeiros', 'equipe': 'Serra Pedal', 'modalidade': 'cic', 'modalidade_nome': 'Ciclismo', 'provas': 4, 'pontos': 320},
    {'pos': 2, 'iniciais': 'AL', 'nome': 'Ana Beatriz Lima', 'equipe': 'Atletas do Oeste', 'modalidade': 'atl', 'modalidade_nome': 'Atletismo', 'provas': 4, 'pontos': 295},
    {'pos': 3, 'iniciais': 'RS', 'nome': 'Rafael Souza', 'equipe': 'Serra Pedal', 'modalidade': 'cic', 'modalidade_nome': 'Ciclismo', 'provas': 4, 'pontos': 270},
    {'pos': 4, 'iniciais': 'CF', 'nome': 'Camila Ferreira', 'equipe': 'Atletas do Oeste', 'modalidade': 'atl', 'modalidade_nome': 'Atletismo', 'provas': 3, 'pontos': 240},
    {'pos': 5, 'iniciais': 'MC', 'nome': 'Mariana Costa', 'equipe': 'Pedal Potiguar', 'modalidade': 'cic', 'modalidade_nome': 'Ciclismo', 'provas': 3, 'pontos': 215},
    {'pos': 6, 'iniciais': 'JA', 'nome': 'João Pedro Alves', 'equipe': '', 'modalidade': 'atl', 'modalidade_nome': 'Atletismo', 'provas': 3, 'pontos': 190},
    {'pos': 7, 'iniciais': 'TN', 'nome': 'Thiago Nogueira', 'equipe': 'Corredores do Alto Oeste', 'modalidade': 'atl', 'modalidade_nome': 'Atletismo', 'provas': 2, 'pontos': 170},
    {'pos': 8, 'iniciais': 'LD', 'nome': 'Larissa Duarte', 'equipe': 'Sertão Sport', 'modalidade': 'atl', 'modalidade_nome': 'Atletismo', 'provas': 2, 'pontos': 150},
]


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


def ranking_geral(request):
    maior = RANKING[0]['pontos']
    ranking = [dict(item, barra=round(item['pontos'] * 100 / maior)) for item in RANKING]
    # Pódio na ordem do protótipo: 2º, 1º e 3º (o 1º fica no meio e maior)
    podio = [
        {'item': ranking[1], 'cor': '#98a2b3', 'classe': ''},
        {'item': ranking[0], 'cor': '#FF6B35', 'classe': 'primeiro'},
        {'item': ranking[2], 'cor': '#b97a4b', 'classe': ''},
    ]
    contexto = {'ranking': ranking, 'podio': podio, 'total_atletas': 128}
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