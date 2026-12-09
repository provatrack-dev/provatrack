import re
from pathlib import Path

falhas = []


def editar(caminho, edicoes):
    """edicoes = lista de (descricao, funcao(texto) -> texto novo). Só grava se TODAS funcionarem."""
    arquivo = Path(caminho)
    texto = arquivo.read_text(encoding='utf-8')
    novo = texto
    for descricao, funcao in edicoes:
        resultado = funcao(novo)
        if resultado == novo:
            falhas.append(f'{caminho}: não encontrei -> {descricao}')
            print(f'  FALHOU  {caminho}: {descricao}')
            return
        novo = resultado
    arquivo.write_text(novo, encoding='utf-8', newline='')
    print(f'  ok      {caminho}')


# ---------- 1) @login_required nas views de novo, editar e excluir ----------
IMPORT = 'from django.contrib.auth.decorators import login_required\n'
VIEWS = {
    'equipes/views.py': ['equipe_form', 'equipe_editar', 'equipe_excluir'],
    'atletas/views.py': ['atleta_form', 'atleta_editar', 'atleta_excluir'],
    'provas/views.py': ['prova_form', 'prova_editar', 'prova_excluir'],
    'resultados/views.py': ['resultado_form', 'resultado_editar', 'resultado_excluir'],
}


def decorar(nomes):
    def funcao(texto):
        for nome in nomes:
            if f'@login_required\ndef {nome}(' in texto:
                continue
            texto = texto.replace(f'\ndef {nome}(', f'\n@login_required\ndef {nome}(', 1)
        if IMPORT not in texto:
            texto = texto.replace('from django.contrib import messages\n',
                                  'from django.contrib import messages\n' + IMPORT, 1)
        return texto
    return funcao


print('Views:')
for caminho, nomes in VIEWS.items():
    editar(caminho, [('@login_required', decorar(nomes))])

# ---------- 2) Esconder Novo, Editar e Excluir de quem não está logado ----------
SE = '{% if user.is_authenticated %}'
FIM = '{% endif %}'


def envolver(trecho):
    return lambda t: t.replace(trecho, SE + trecho + FIM, 1) if trecho in t and (SE + trecho) not in t else t


def envolver_acoes(texto):
    return re.sub(r'(?<!\{% endif %\})(<td><div class="acoes-linha">.*?</div></td>)',
                  lambda m: m.group(1) if texto[max(0, m.start() - len(SE)):m.start()] == SE else SE + m.group(1) + FIM,
                  texto, count=1)


print('Templates:')
editar('equipes/templates/equipes/lista.html', [
    ('botão Nova equipe', envolver('<a class="btn btn-primario" href="{% url \'equipes:nova\' %}">+ Nova equipe</a>')),
    ('cabeçalho Ações', envolver('<th>Ações</th>')),
    ('Editar/Excluir', envolver_acoes)])
editar('atletas/templates/atletas/lista.html', [
    ('botão Novo atleta', envolver('<a class="btn btn-primario" href="{% url \'atletas:novo\' %}">+ Novo atleta</a>')),
    ('cabeçalho Ações', envolver('<th>Ações</th>')),
    ('Editar/Excluir', envolver_acoes)])
editar('resultados/templates/resultados/lista.html', [
    ('botão Lançar resultado', envolver('<a class="btn btn-primario" href="{% url \'resultados:novo\' %}">+ Lançar resultado</a>')),
    ('cabeçalho Ações', envolver('<th>Ações</th>')),
    ('Editar/Excluir', envolver_acoes)])
editar('provas/templates/provas/lista.html', [
    ('botão Nova prova', envolver('<a class="btn btn-primario" href="{% url \'provas:nova\' %}">+ Nova prova</a>'))])
editar('provas/templates/provas/detalhe.html', [
    ('Editar prova + Excluir prova', envolver(
        '<a class="btn btn-secundario" href="{% url \'provas:editar\' prova.pk %}">Editar prova</a>'
        '<a class="btn btn-secundario perigo" href="{% url \'provas:excluir\' prova.pk %}">Excluir prova</a>'))])

print()
if falhas:
    print('ATENÇÃO, algo não foi encontrado (nada foi gravado nesses arquivos):')
    for f in falhas:
        print(' -', f)
else:
    print('Tudo certo. Pode apagar este script.')