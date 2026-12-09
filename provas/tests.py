from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from atletas.models import Atleta
from resultados.models import Resultado

from .models import Prova

DADOS_VALIDOS = {
    'nome': 'Corrida de Teste', 'modalidade': 'atletismo', 'data': '15/12/2026',
    'local': 'Caicó, RN', 'distancia_km': '10,5', 'status': 'aberta',
}


class ProvaTestCase(TestCase):
    def setUp(self):
        User.objects.create_user('admin', password='senha123')
        self.prova = Prova.objects.create(nome='Copa Alto Oeste', modalidade='ciclismo', data=timezone.localdate(),
                                          local='Mossoró, RN', distancia_km=60)

    def entrar(self):
        self.client.login(username='admin', password='senha123')

    def criar_resultado(self, nome='Lucas', posicao=1, pontos=100):
        atleta = Atleta.objects.create(nome=nome, sexo='M', modalidade='ciclismo')
        return Resultado.objects.create(atleta=atleta, prova=self.prova, posicao=posicao,
                                        tempo=timedelta(hours=1), pontos=pontos)


class ListaEDetalheProvaTests(ProvaTestCase):
    def test_lista_abre_sem_login_e_mostra_provas_do_banco(self):
        resposta = self.client.get(reverse('provas:lista'))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Copa Alto Oeste')

    def test_detalhe_mostra_a_prova_e_a_classificacao(self):
        self.criar_resultado('Lucas Medeiros')
        resposta = self.client.get(reverse('provas:detalhe', args=[self.prova.pk]))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Copa Alto Oeste')
        self.assertContains(resposta, 'Lucas Medeiros')

    def test_detalhe_inexistente_da_404(self):
        self.assertEqual(self.client.get(reverse('provas:detalhe', args=[9999])).status_code, 404)

    def test_visitante_nao_ve_botoes_de_escrita(self):
        resposta = self.client.get(reverse('provas:detalhe', args=[self.prova.pk]))
        self.assertNotContains(resposta, reverse('provas:editar', args=[self.prova.pk]))
        self.assertNotContains(resposta, reverse('provas:excluir', args=[self.prova.pk]))

    def test_logado_ve_botoes_de_escrita(self):
        self.entrar()
        resposta = self.client.get(reverse('provas:detalhe', args=[self.prova.pk]))
        self.assertContains(resposta, reverse('provas:editar', args=[self.prova.pk]))
        self.assertContains(resposta, reverse('provas:excluir', args=[self.prova.pk]))


class CadastroProvaTests(ProvaTestCase):
    def test_cadastro_exige_login(self):
        url = reverse('provas:nova')
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url, DADOS_VALIDOS)
        self.assertEqual(Prova.objects.count(), 1)

    def test_cadastro_valido_cria_prova_e_mostra_mensagem(self):
        self.entrar()
        resposta = self.client.post(reverse('provas:nova'), DADOS_VALIDOS, follow=True)
        self.assertRedirects(resposta, reverse('provas:lista'))
        self.assertContains(resposta, 'Prova cadastrada com sucesso!')
        self.assertEqual(str(Prova.objects.get(nome='Corrida de Teste').distancia_km), '10.50')

    def test_distancia_zero_nao_cadastra_e_mostra_erro(self):
        self.entrar()
        resposta = self.client.post(reverse('provas:nova'), dict(DADOS_VALIDOS, distancia_km='0'))
        self.assertEqual(Prova.objects.count(), 1)
        self.assertContains(resposta, 'A distância deve ser maior que zero.')
        self.assertContains(resposta, 'Não foi possível salvar')

    def test_data_invalida_nao_cadastra(self):
        self.entrar()
        self.client.post(reverse('provas:nova'), dict(DADOS_VALIDOS, data='31/02/2026'))
        self.assertEqual(Prova.objects.count(), 1)


class EdicaoProvaTests(ProvaTestCase):
    def test_edicao_exige_login(self):
        url = reverse('provas:editar', args=[self.prova.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')

    def test_edicao_altera_e_volta_ao_detalhe(self):
        self.entrar()
        url = reverse('provas:editar', args=[self.prova.pk])
        resposta = self.client.post(url, dict(DADOS_VALIDOS, nome='Copa Renomeada'), follow=True)
        self.assertRedirects(resposta, reverse('provas:detalhe', args=[self.prova.pk]))
        self.assertContains(resposta, 'Prova atualizada com sucesso!')
        self.prova.refresh_from_db()
        self.assertEqual(self.prova.nome, 'Copa Renomeada')


class ExclusaoProvaTests(ProvaTestCase):
    def test_exclusao_exige_login(self):
        url = reverse('provas:excluir', args=[self.prova.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url)
        self.assertTrue(Prova.objects.filter(pk=self.prova.pk).exists())

    def test_get_mostra_confirmacao_e_nao_apaga(self):
        self.entrar()
        resposta = self.client.get(reverse('provas:excluir', args=[self.prova.pk]))
        self.assertContains(resposta, 'Deseja realmente excluir')
        self.assertTrue(Prova.objects.filter(pk=self.prova.pk).exists())

    def test_post_apaga_e_mostra_mensagem(self):
        self.entrar()
        resposta = self.client.post(reverse('provas:excluir', args=[self.prova.pk]), follow=True)
        self.assertRedirects(resposta, reverse('provas:lista'))
        self.assertContains(resposta, 'excluída com sucesso')
        self.assertFalse(Prova.objects.filter(pk=self.prova.pk).exists())

    def test_excluir_prova_apaga_os_resultados_dela_mas_mantem_os_atletas(self):
        self.criar_resultado('Lucas')
        self.criar_resultado('Rafael', posicao=2, pontos=80)
        self.entrar()
        self.client.post(reverse('provas:excluir', args=[self.prova.pk]))
        self.assertEqual(Resultado.objects.count(), 0)
        self.assertEqual(Atleta.objects.count(), 2)

    def test_aviso_mostra_quantidade_de_resultados(self):
        self.criar_resultado('Lucas')
        self.criar_resultado('Rafael', posicao=2, pontos=80)
        self.entrar()
        resposta = self.client.get(reverse('provas:excluir', args=[self.prova.pk]))
        self.assertContains(resposta, '2 resultados')

    def test_excluir_prova_inexistente_da_404(self):
        self.entrar()
        self.assertEqual(self.client.post(reverse('provas:excluir', args=[9999])).status_code, 404)