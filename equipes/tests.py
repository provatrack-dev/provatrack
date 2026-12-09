from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from atletas.models import Atleta

from .models import Equipe

DADOS_VALIDOS = {'nome': 'Equipe Nova', 'sigla': 'enw', 'modalidade': 'ciclismo', 'cidade': 'Pau dos Ferros', 'uf': 'rn'}


class EquipeTestCase(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user('admin', password='senha123')
        self.equipe = Equipe.objects.create(nome='Serra Pedal', sigla='SPE', modalidade='ciclismo')

    def entrar(self):
        self.client.login(username='admin', password='senha123')


class ListaEquipesTests(EquipeTestCase):
    def test_lista_abre_sem_login_e_mostra_equipes_do_banco(self):
        resposta = self.client.get(reverse('equipes:lista'))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Serra Pedal')

    def test_visitante_nao_ve_botoes_de_escrita(self):
        resposta = self.client.get(reverse('equipes:lista'))
        self.assertNotContains(resposta, reverse('equipes:nova'))
        self.assertNotContains(resposta, reverse('equipes:editar', args=[self.equipe.pk]))
        self.assertNotContains(resposta, reverse('equipes:excluir', args=[self.equipe.pk]))

    def test_logado_ve_botoes_de_escrita(self):
        self.entrar()
        resposta = self.client.get(reverse('equipes:lista'))
        self.assertContains(resposta, reverse('equipes:nova'))
        self.assertContains(resposta, reverse('equipes:editar', args=[self.equipe.pk]))
        self.assertContains(resposta, reverse('equipes:excluir', args=[self.equipe.pk]))


class CadastroEquipeTests(EquipeTestCase):
    def test_cadastro_exige_login(self):
        url = reverse('equipes:nova')
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url, DADOS_VALIDOS)
        self.assertEqual(Equipe.objects.count(), 1)

    def test_cadastro_valido_cria_equipe_e_mostra_mensagem(self):
        self.entrar()
        resposta = self.client.post(reverse('equipes:nova'), DADOS_VALIDOS, follow=True)
        self.assertRedirects(resposta, reverse('equipes:lista'))
        self.assertContains(resposta, 'Equipe cadastrada com sucesso!')
        nova = Equipe.objects.get(nome='Equipe Nova')
        self.assertEqual(nova.sigla, 'ENW')  # sigla é salva em maiúsculas
        self.assertEqual(nova.uf, 'RN')

    def test_nome_repetido_nao_cadastra_e_mostra_erro(self):
        self.entrar()
        resposta = self.client.post(reverse('equipes:nova'), dict(DADOS_VALIDOS, nome='serra pedal'))
        self.assertEqual(Equipe.objects.count(), 1)
        self.assertContains(resposta, 'Já existe uma equipe com esse nome.')
        self.assertContains(resposta, 'Não foi possível salvar')

    def test_uf_invalida_nao_cadastra(self):
        self.entrar()
        resposta = self.client.post(reverse('equipes:nova'), dict(DADOS_VALIDOS, uf='R1'))
        self.assertEqual(Equipe.objects.count(), 1)
        self.assertContains(resposta, 'Informe a UF com 2 letras')


class EdicaoEquipeTests(EquipeTestCase):
    def test_edicao_exige_login(self):
        url = reverse('equipes:editar', args=[self.equipe.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')

    def test_edicao_altera_a_equipe_e_mostra_mensagem(self):
        self.entrar()
        url = reverse('equipes:editar', args=[self.equipe.pk])
        resposta = self.client.post(url, dict(DADOS_VALIDOS, nome='Serra Pedal Elite'), follow=True)
        self.assertContains(resposta, 'Equipe atualizada com sucesso!')
        self.equipe.refresh_from_db()
        self.assertEqual(self.equipe.nome, 'Serra Pedal Elite')

    def test_editar_mantendo_o_proprio_nome_e_permitido(self):
        self.entrar()
        url = reverse('equipes:editar', args=[self.equipe.pk])
        resposta = self.client.post(url, dict(DADOS_VALIDOS, nome='Serra Pedal'))
        self.assertEqual(resposta.status_code, 302)

    def test_editar_equipe_inexistente_da_404(self):
        self.entrar()
        self.assertEqual(self.client.get(reverse('equipes:editar', args=[9999])).status_code, 404)


class ExclusaoEquipeTests(EquipeTestCase):
    def test_exclusao_exige_login(self):
        url = reverse('equipes:excluir', args=[self.equipe.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url)
        self.assertTrue(Equipe.objects.filter(pk=self.equipe.pk).exists())

    def test_get_mostra_confirmacao_e_nao_apaga(self):
        self.entrar()
        resposta = self.client.get(reverse('equipes:excluir', args=[self.equipe.pk]))
        self.assertContains(resposta, 'Deseja realmente excluir')
        self.assertTrue(Equipe.objects.filter(pk=self.equipe.pk).exists())

    def test_post_apaga_e_mostra_mensagem(self):
        self.entrar()
        resposta = self.client.post(reverse('equipes:excluir', args=[self.equipe.pk]), follow=True)
        self.assertContains(resposta, 'excluída com sucesso')
        self.assertFalse(Equipe.objects.filter(pk=self.equipe.pk).exists())

    def test_excluir_equipe_mantem_os_atletas_como_avulsos(self):
        atleta = Atleta.objects.create(nome='Lucas', sexo='M', modalidade='ciclismo', equipe=self.equipe)
        self.entrar()
        self.client.post(reverse('equipes:excluir', args=[self.equipe.pk]))
        atleta.refresh_from_db()
        self.assertIsNone(atleta.equipe)

    def test_aviso_mostra_quantidade_de_atletas(self):
        Atleta.objects.create(nome='Lucas', sexo='M', modalidade='ciclismo', equipe=self.equipe)
        Atleta.objects.create(nome='Rafael', sexo='M', modalidade='ciclismo', equipe=self.equipe)
        self.entrar()
        resposta = self.client.get(reverse('equipes:excluir', args=[self.equipe.pk]))
        self.assertContains(resposta, '2 atletas')