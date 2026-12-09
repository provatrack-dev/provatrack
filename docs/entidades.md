# Entidades e campos do ProvaTrack

## Visão geral

O sistema gerencia provas de ciclismo e atletismo. Tem 4 entidades principais:
Equipe, Atleta, Prova e Resultado.

## 1. Equipe

| Campo | Tipo | Observação |
|---|---|---|
| nome | Texto (100) | Obrigatório |
| sigla | Texto (10) | Ex.: SPE |
| cidade | Texto (100) | |
| uf | Texto (2) | Ex.: RN |
| modalidade | Escolha | Ciclismo, Atletismo ou Ambas |

## 2. Atleta

| Campo | Tipo | Observação |
|---|---|---|
| nome | Texto (150) | Obrigatório |
| data_nascimento | Data | |
| sexo | Escolha | Masculino ou Feminino |
| cidade | Texto (100) | |
| modalidade | Escolha | Ciclismo ou Atletismo |
| equipe | Chave estrangeira (Equipe) | Opcional, pode ser atleta avulso |

## 3. Prova

| Campo | Tipo | Observação |
|---|---|---|
| nome | Texto (150) | Obrigatório |
| modalidade | Escolha | Ciclismo ou Atletismo |
| data | Data | |
| local | Texto (150) | |
| distancia_km | Decimal | Ex.: 42.2 |
| status | Escolha | Aberta, Em andamento ou Encerrada |
| descricao | Texto longo | Opcional. Resumo da prova (percurso, categorias) |

## 4. Resultado

| Campo | Tipo | Observação |
|---|---|---|
| atleta | Chave estrangeira (Atleta) | Obrigatório |
| prova | Chave estrangeira (Prova) | Obrigatório |
| posicao | Número inteiro | Colocação final |
| tempo | Duração | Ex.: 01:32:15 |
| pontos | Número inteiro | Para o ranking |

Regra: um atleta só pode ter um resultado por prova.

## Relacionamentos

- **Atleta pertence a Equipe** (N para 1): uma equipe tem vários atletas, e cada atleta pertence a no máximo uma equipe.
- **Resultado pertence a Atleta** (N para 1): um atleta pode ter vários resultados.
- **Resultado pertence a Prova** (N para 1): uma prova gera vários resultados, um por atleta participante.
- **Atleta e Prova** (N para N): a tabela Resultado faz essa ligação e guarda posição, tempo e pontos.

## Regras de exclusão

| Ao excluir | O que acontece |
|---|---|
| Equipe | Os atletas continuam cadastrados, como avulsos (`equipe` vira vazio) |
| Atleta | Os resultados dele são apagados junto |
| Prova | Os resultados dela são apagados; os atletas continuam |

## Ranking

Não é uma tabela: é calculado na hora a partir dos Resultados. Os pontos de cada atleta são somados em todas as provas (`resultados/ranking.py`, função `calcular_ranking`). Quem não tem resultado não aparece. O filtro por modalidade recalcula as posições dentro da modalidade.

## Login

O sistema usa os usuários que o Django já traz pronto (`django.contrib.auth`), sem entidade extra. O usuário é criado com `python manage.py createsuperuser`. Quem não está logado só consulta; quem está logado também cadastra, edita e exclui.

## Organização em apps

| App | Entidade / função | URLs (prefixo) |
|---|---|---|
| `core` | Home, login, logout | `/`, `/login/`, `/logout/` |
| `equipes` | Equipe | `/equipes/` |
| `atletas` | Atleta | `/atletas/` |
| `provas` | Prova | `/provas/` |
| `resultados` | Resultado e ranking | `/resultados/` |

Cada app tem o seu `urls.py` com `app_name`, então as rotas são usadas pelo nome com namespace, por exemplo `{% url 'atletas:lista' %}` e `reverse('provas:detalhe', args=[1])`.

## Rotas

| Nome | Endereço |
|---|---|
| `home` | `/` |
| `login`, `logout` | `/login/`, `/logout/` |
| `equipes:lista`, `nova`, `editar`, `excluir` | `/equipes/`, `/equipes/nova/`, `/equipes/<id>/editar/`, `/equipes/<id>/excluir/` |
| `atletas:lista`, `novo`, `editar`, `excluir` | `/atletas/`, `/atletas/novo/`, `/atletas/<id>/editar/`, `/atletas/<id>/excluir/` |
| `provas:lista`, `detalhe`, `nova`, `editar`, `excluir` | `/provas/`, `/provas/<id>/`, `/provas/nova/`, `/provas/<id>/editar/`, `/provas/<id>/excluir/` |
| `resultados:lista`, `ranking`, `novo`, `editar`, `excluir` | `/resultados/`, `/resultados/ranking/`, `/resultados/novo/`, `/resultados/<id>/editar/`, `/resultados/<id>/excluir/` |