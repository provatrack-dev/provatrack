from django.shortcuts import render

from provas.models import Prova

from .models import Resultado

# Dados de exemplo (iguais aos dos protótipos). Nos próximos itens viram o model Resultado.
PROVAS_OPCOES = ['Corrida Rústica do IFRN', 'Circuito de Pista Alto Oeste', 'Copa Alto Oeste de Ciclismo']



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


def resultado_form(request):
    # Por enquanto só mostra o formulário; salvar de verdade fica para os próximos itens.
    contexto = {
        'provas_opcoes': PROVAS_OPCOES,
        'atletas_opcoes': ['Ana Beatriz Lima', 'Camila Ferreira', 'Lucas Medeiros'],
    }
    return render(request, 'resultados/form.html', contexto)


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