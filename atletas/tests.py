from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from equipes.models import Equipe
from provas.models import Prova
from resultados.models import Resultado

from .models import Atleta

DADOS_VALIDOS = {
    'nome': 'Ana Lima', 'data_nascimento': '10/05/2000', 'sexo': 'F',
    'cidade': 'Mossoró', 'modalidade': 'atletismo', 'equipe': '',
}


class AtletaTestCase(TestCase):
    def setUp(self):
        User.objects.create_user('admin', password='senha123')
        self.equipe = Equipe.objects.create(nome='Serra Pedal')
        self.atleta = Atleta.objects.create(nome='Lucas Medeiros', sexo='M', modalidade='ciclismo', equipe=self.equipe)

    def entrar(self):
        self.client.login(username='admin', password='senha123')


class ListaAtletasTests(AtletaTestCase):
    def test_lista_abre_sem_login_e_mostra_atletas_do_banco(self):
        resposta = self.client.get(reverse('atletas:lista'))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Lucas Medeiros')

    def test_visitante_nao_ve_botoes_de_escrita(self):
        resposta = self.client.get(reverse('atletas:lista'))
        self.assertNotContains(resposta, reverse('atletas:novo'))
        self.assertNotContains(resposta, reverse('atletas:excluir', args=[self.atleta.pk]))

    def test_logado_ve_botoes_de_escrita(self):
        self.entrar()
        resposta = self.client.get(reverse('atletas:lista'))
        self.assertContains(resposta, reverse('atletas:novo'))
        self.assertContains(resposta, reverse('atletas:editar', args=[self.atleta.pk]))
        self.assertContains(resposta, reverse('atletas:excluir', args=[self.atleta.pk]))


class CadastroAtletaTests(AtletaTestCase):
    def test_cadastro_exige_login(self):
        url = reverse('atletas:novo')
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url, DADOS_VALIDOS)
        self.assertEqual(Atleta.objects.count(), 1)

    def test_cadastro_valido_cria_atleta_avulso_e_mostra_mensagem(self):
        self.entrar()
        resposta = self.client.post(reverse('atletas:novo'), DADOS_VALIDOS, follow=True)
        self.assertRedirects(resposta, reverse('atletas:lista'))
        self.assertContains(resposta, 'Atleta cadastrado com sucesso!')
        self.assertIsNone(Atleta.objects.get(nome='Ana Lima').equipe)

    def test_atleta_com_equipe(self):
        self.entrar()
        self.client.post(reverse('atletas:novo'), dict(DADOS_VALIDOS, equipe=self.equipe.pk))
        self.assertEqual(Atleta.objects.get(nome='Ana Lima').equipe, self.equipe)

    def test_nascimento_no_futuro_nao_cadastra(self):
        self.entrar()
        futuro = (timezone.localdate() + timedelta(days=30)).strftime('%d/%m/%Y')
        resposta = self.client.post(reverse('atletas:novo'), dict(DADOS_VALIDOS, data_nascimento=futuro))
        self.assertEqual(Atleta.objects.count(), 1)
        self.assertContains(resposta, 'não pode estar no futuro')
        self.assertContains(resposta, 'Não foi possível salvar')

    def test_campos_obrigatorios(self):
        self.entrar()
        resposta = self.client.post(reverse('atletas:novo'), {'nome': ''})
        self.assertEqual(Atleta.objects.count(), 1)
        self.assertEqual(resposta.status_code, 200)


class EdicaoAtletaTests(AtletaTestCase):
    def test_edicao_exige_login(self):
        url = reverse('atletas:editar', args=[self.atleta.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')

    def test_edicao_altera_o_atleta_e_mostra_mensagem(self):
        self.entrar()
        url = reverse('atletas:editar', args=[self.atleta.pk])
        dados = dict(DADOS_VALIDOS, nome='Lucas M. Medeiros', sexo='M', modalidade='ciclismo')
        resposta = self.client.post(url, dados, follow=True)
        self.assertContains(resposta, 'Atleta atualizado com sucesso!')
        self.atleta.refresh_from_db()
        self.assertEqual(self.atleta.nome, 'Lucas M. Medeiros')

    def test_atleta_inexistente_da_404(self):
        self.entrar()
        self.assertEqual(self.client.get(reverse('atletas:editar', args=[9999])).status_code, 404)


class ExclusaoAtletaTests(AtletaTestCase):
    def criar_resultados(self, quantidade):
        for i in range(quantidade):
            prova = Prova.objects.create(nome=f'Prova {i}', modalidade='ciclismo', data=timezone.localdate(),
                                         local='Pau dos Ferros', distancia_km=10)
            Resultado.objects.create(atleta=self.atleta, prova=prova, posicao=1, tempo=timedelta(hours=1), pontos=10)

    def test_exclusao_exige_login(self):
        url = reverse('atletas:excluir', args=[self.atleta.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url)
        self.assertTrue(Atleta.objects.filter(pk=self.atleta.pk).exists())

    def test_get_mostra_confirmacao_e_nao_apaga(self):
        self.entrar()
        resposta = self.client.get(reverse('atletas:excluir', args=[self.atleta.pk]))
        self.assertContains(resposta, 'Deseja realmente excluir')
        self.assertTrue(Atleta.objects.filter(pk=self.atleta.pk).exists())

    def test_post_apaga_e_mostra_mensagem(self):
        self.entrar()
        resposta = self.client.post(reverse('atletas:excluir', args=[self.atleta.pk]), follow=True)
        self.assertContains(resposta, 'excluído com sucesso')
        self.assertFalse(Atleta.objects.filter(pk=self.atleta.pk).exists())

    def test_excluir_atleta_apaga_os_resultados_dele(self):
        self.criar_resultados(2)
        self.entrar()
        self.client.post(reverse('atletas:excluir', args=[self.atleta.pk]))
        self.assertEqual(Resultado.objects.count(), 0)

    def test_aviso_mostra_quantidade_de_resultados(self):
        self.criar_resultados(3)
        self.entrar()
        resposta = self.client.get(reverse('atletas:excluir', args=[self.atleta.pk]))
        self.assertContains(resposta, '3 resultados')