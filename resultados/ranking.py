from django.db.models import Count, Sum

from atletas.models import Atleta

# valor do filtro (?modalidade=) -> classe CSS da tag de modalidade
MODALIDADES_RANKING = {'ciclismo': 'cic', 'atletismo': 'atl'}


def calcular_ranking(modalidade=''):
    """Soma os pontos de cada atleta em todas as provas e devolve a lista ordenada (maior primeiro).

    Quem não tem nenhum resultado fica de fora. Se `modalidade` for 'ciclismo' ou 'atletismo',
    só entram os atletas dessa modalidade e as posições são calculadas dentro dela.
    """
    atletas = (
        Atleta.objects.select_related('equipe')
        .annotate(total_pontos=Sum('resultados__pontos'), total_provas=Count('resultados'))
        .filter(total_provas__gt=0)
        .order_by('-total_pontos', 'nome')
    )
    if modalidade in MODALIDADES_RANKING:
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
    return ranking