# ProvaTrack

Sistema web para gerenciar provas de ciclismo e atletismo: atletas, equipes, provas, resultados e ranking geral.

Projeto da disciplina de Desenvolvimento de Sistemas Web, IFRN, Campus Pau dos Ferros.

## Sobre o sistema

Organizar uma prova esportiva costuma envolver planilhas e mensagens soltas: quem participa, de qual equipe, quanto tempo fez e quem ganhou. O ProvaTrack reúne tudo em um só lugar: cadastro de atletas e equipes, criação de provas, lançamento de resultados e consulta do ranking geral.

O que o sistema faz:

- **Visitante** (sem login): consulta a home, as listas de equipes, atletas, provas e resultados, o detalhe de cada prova e o ranking geral.
- **Usuário logado**: além de consultar, cadastra, edita e exclui equipes, atletas, provas e resultados.
- **Ranking**: calculado automaticamente somando os pontos de cada atleta em todas as provas, com filtro por modalidade.

## Tecnologias

Python 3.12 ou mais recente, Django 6.1, SQLite, HTML, CSS e JavaScript.

## Como executar

Você precisa ter o Python (3.12 ou mais recente) e o Git instalados.

1. Baixe o projeto e entre na pasta:
   ```bash
   git clone https://github.com/provatrack-dev/provatrack.git
   cd provatrack
   ```
2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # Linux ou macOS
   ```
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Crie o banco de dados (SQLite):
   ```bash
   python manage.py migrate
   ```
5. Crie o usuário administrador (ele serve para entrar no sistema e no Django Admin). O comando pede nome de usuário, e-mail (pode deixar em branco) e senha:
   ```bash
   python manage.py createsuperuser
   ```
6. (Opcional) Carregue os dados de exemplo: 5 equipes, 11 atletas, 6 provas e 8 resultados. Pode ser rodado mais de uma vez sem duplicar os dados.
   ```bash
   python manage.py carregar_dados
   ```
7. Inicie o servidor:
   ```bash
   python manage.py runserver
   ```

Depois acesse:

- Sistema: http://127.0.0.1:8000/
- Django Admin: http://127.0.0.1:8000/admin/

## Como fazer login

1. Abra http://127.0.0.1:8000/login/ (ou clique em **Entrar** no menu).
2. Digite o usuário e a senha criados no passo 5.
3. Depois de entrar, os botões de cadastrar, editar e excluir aparecem nas telas. Para sair, clique em **Sair** no menu.

Quem tenta abrir uma tela de cadastro, edição ou exclusão sem estar logado é levado para o login e volta para a tela pedida depois de entrar.

## Como rodar os testes

```bash
python manage.py test
```

Os testes cobrem listas, cadastro, edição, exclusão, ranking, login e rotas protegidas de todos os apps.

## Organização do projeto

```
provatrack/         configurações do projeto (settings.py, urls.py)
core/               home, login, logout e o comando carregar_dados
equipes/            cadastro de equipes
atletas/            cadastro de atletas
provas/             cadastro de provas e página de detalhe
resultados/         resultados das provas e ranking geral (ranking.py)
templates/          base.html, página 404 e trechos reutilizáveis (navbar, mensagens)
docs/               requisitos, casos de uso, entidades, layout e protótipos
```

Cada app tem seus próprios `models.py`, `views.py`, `urls.py`, `tests.py` e `templates/`.

## Rotas

| Endereço | Tela | Precisa de login |
|---|---|---|
| `/` | Home | não |
| `/login/` e `/logout/` | Entrar e sair | não |
| `/equipes/` | Lista de equipes | não |
| `/equipes/nova/`, `/equipes/<id>/editar/`, `/equipes/<id>/excluir/` | Cadastrar, editar e excluir equipe | **sim** |
| `/atletas/` | Lista de atletas | não |
| `/atletas/novo/`, `/atletas/<id>/editar/`, `/atletas/<id>/excluir/` | Cadastrar, editar e excluir atleta | **sim** |
| `/provas/` e `/provas/<id>/` | Lista e detalhe da prova | não |
| `/provas/nova/`, `/provas/<id>/editar/`, `/provas/<id>/excluir/` | Cadastrar, editar e excluir prova | **sim** |
| `/resultados/` | Resultados por prova | não |
| `/resultados/ranking/` | Ranking geral (filtro `?modalidade=ciclismo` ou `atletismo`) | não |
| `/resultados/novo/`, `/resultados/<id>/editar/`, `/resultados/<id>/excluir/` | Lançar, editar e excluir resultado | **sim** |
| `/admin/` | Django Admin | usuário staff |

## Regras de exclusão

- Excluir uma **equipe** não apaga os atletas: eles ficam como avulsos.
- Excluir um **atleta** apaga também os resultados dele.
- Excluir uma **prova** apaga os resultados dela, mas mantém os atletas.

A tela de confirmação mostra quantos itens serão afetados antes de apagar.

## Documentação

Requisitos, casos de uso, entidades, protótipos e organização do projeto estão no **[Wiki](https://github.com/provatrack-dev/provatrack/wiki)**.

- [Documento de requisitos](docs/requisitos.md)
- [Diagrama de casos de uso](docs/casos-de-uso.md)
- [Entidades e campos](docs/entidades.md)

## Equipe

- Samuel ([SamuelFCD](https://github.com/SamuelFCD))
- Vitor ([gabrieldntss](https://github.com/gabrieldntss))