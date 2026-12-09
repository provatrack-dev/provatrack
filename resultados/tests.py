from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from atletas.models import Atleta
from equipes.models import Equipe
from provas.models import Prova

from .models import Resultado
from .ranking import calcular_ranking


class ResultadoTestCase(TestCase):
    def setUp(self):
        User.objects.create_user('admin', password='senha123')
        self.equipe = Equipe.objects.create(nome='Serra Pedal')
        self.ana = Atleta.objects.create(nome='Ana Lima', sexo='F', modalidade='atletismo', equipe=self.equipe)
        self.lucas = Atleta.objects.create(nome='Lucas Medeiros', sexo='M', modalidade='ciclismo')
        self.sem_resultado = Atleta.objects.create(nome='Sem Resultado', sexo='M', modalidade='atletismo')
        self.prova1 = self.nova_prova('Prova Um')
        self.prova2 = self.nova_prova('Prova Dois')

    def nova_prova(self, nome):
        return Prova.objects.create(nome=nome, modalidade='atletismo', data=timezone.localdate(),
                                    local='Caicó, RN', distancia_km=10)

    def resultado(self, atleta, prova, posicao, pontos):
        return Resultado.objects.create(atleta=atleta, prova=prova, posicao=posicao,
                                        tempo=timedelta(minutes=50), pontos=pontos)

    def entrar(self):
        self.client.login(username='admin', password='senha123')

    def dados(self, **extra):
        dados = {'prova': self.prova1.pk, 'atleta': self.ana.pk, 'posicao': '1', 'tempo': '00:50:00', 'pontos': '100'}
        dados.update(extra)
        return dados


class ListaResultadosTests(ResultadoTestCase):
    def test_lista_abre_sem_login_e_mostra_resultados_da_prova(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        resposta = self.client.get(reverse('resultados:lista') + f'?prova={self.prova1.pk}')
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Ana Lima')

    def test_lista_sem_provas_nao_da_erro(self):
        Prova.objects.all().delete()
        self.assertEqual(self.client.get(reverse('resultados:lista')).status_code, 200)

    def test_prova_invalida_na_url_nao_da_erro(self):
        self.assertEqual(self.client.get(reverse('resultados:lista') + '?prova=abc').status_code, 200)
        self.assertEqual(self.client.get(reverse('resultados:lista') + '?prova=9999').status_code, 200)

    def test_visitante_nao_ve_botoes_de_escrita(self):
        resultado = self.resultado(self.ana, self.prova1, 1, 100)
        resposta = self.client.get(reverse('resultados:lista') + f'?prova={self.prova1.pk}')
        self.assertNotContains(resposta, reverse('resultados:novo'))
        self.assertNotContains(resposta, reverse('resultados:excluir', args=[resultado.pk]))

    def test_logado_ve_botoes_de_escrita(self):
        resultado = self.resultado(self.ana, self.prova1, 1, 100)
        self.entrar()
        resposta = self.client.get(reverse('resultados:lista') + f'?prova={self.prova1.pk}')
        self.assertContains(resposta, reverse('resultados:novo'))
        self.assertContains(resposta, reverse('resultados:editar', args=[resultado.pk]))
        self.assertContains(resposta, reverse('resultados:excluir', args=[resultado.pk]))


class CadastroResultadoTests(ResultadoTestCase):
    def test_cadastro_exige_login(self):
        url = reverse('resultados:novo')
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url, self.dados())
        self.assertEqual(Resultado.objects.count(), 0)

    def test_cadastro_valido_cria_resultado_e_volta_na_prova(self):
        self.entrar()
        resposta = self.client.post(reverse('resultados:novo'), self.dados(), follow=True)
        self.assertRedirects(resposta, reverse('resultados:lista') + f'?prova={self.prova1.pk}')
        self.assertContains(resposta, 'Resultado lançado com sucesso!')
        self.assertEqual(Resultado.objects.get().pontos, 100)

    def test_atleta_nao_pode_ter_dois_resultados_na_mesma_prova(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        self.entrar()
        resposta = self.client.post(reverse('resultados:novo'), self.dados(posicao='2'))
        self.assertEqual(Resultado.objects.count(), 1)
        self.assertContains(resposta, 'já tem resultado lançado nesta prova')
        self.assertContains(resposta, 'Não foi possível salvar')

    def test_mesmo_atleta_pode_ter_resultado_em_outra_prova(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        self.entrar()
        self.client.post(reverse('resultados:novo'), self.dados(prova=self.prova2.pk))
        self.assertEqual(Resultado.objects.count(), 2)

    def test_posicao_zero_e_tempo_zero_nao_cadastram(self):
        self.entrar()
        resposta = self.client.post(reverse('resultados:novo'), self.dados(posicao='0'))
        self.assertContains(resposta, 'A posição deve ser 1 ou maior.')
        resposta = self.client.post(reverse('resultados:novo'), self.dados(tempo='00:00:00'))
        self.assertContains(resposta, 'Informe um tempo maior que zero')
        self.assertEqual(Resultado.objects.count(), 0)


class EdicaoResultadoTests(ResultadoTestCase):
    def test_edicao_exige_login(self):
        resultado = self.resultado(self.ana, self.prova1, 1, 100)
        url = reverse('resultados:editar', args=[resultado.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')

    def test_edicao_altera_os_pontos_e_mostra_mensagem(self):
        resultado = self.resultado(self.ana, self.prova1, 1, 100)
        self.entrar()
        url = reverse('resultados:editar', args=[resultado.pk])
        resposta = self.client.post(url, self.dados(pontos='150'), follow=True)
        self.assertContains(resposta, 'Resultado atualizado com sucesso!')
        resultado.refresh_from_db()
        self.assertEqual(resultado.pontos, 150)

    def test_resultado_inexistente_da_404(self):
        self.entrar()
        self.assertEqual(self.client.get(reverse('resultados:editar', args=[9999])).status_code, 404)


class ExclusaoResultadoTests(ResultadoTestCase):
    def test_exclusao_exige_login(self):
        resultado = self.resultado(self.ana, self.prova1, 1, 100)
        url = reverse('resultados:excluir', args=[resultado.pk])
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')
        self.client.post(url)
        self.assertEqual(Resultado.objects.count(), 1)

    def test_get_mostra_confirmacao_e_nao_apaga(self):
        resultado = self.resultado(self.ana, self.prova1, 1, 100)
        self.entrar()
        resposta = self.client.get(reverse('resultados:excluir', args=[resultado.pk]))
        self.assertContains(resposta, 'Deseja realmente excluir')
        self.assertEqual(Resultado.objects.count(), 1)

    def test_post_apaga_so_aquele_resultado(self):
        apagar = self.resultado(self.ana, self.prova1, 1, 100)
        manter = self.resultado(self.lucas, self.prova1, 2, 80)
        self.entrar()
        resposta = self.client.post(reverse('resultados:excluir', args=[apagar.pk]), follow=True)
        self.assertRedirects(resposta, reverse('resultados:lista') + f'?prova={self.prova1.pk}')
        self.assertContains(resposta, 'Resultado excluído com sucesso!')
        self.assertEqual(list(Resultado.objects.all()), [manter])
        self.assertTrue(Atleta.objects.filter(pk=self.ana.pk).exists())


class RankingTests(ResultadoTestCase):
    def test_ranking_abre_sem_login(self):
        self.assertEqual(self.client.get(reverse('resultados:ranking')).status_code, 200)

    def test_pontos_sao_a_soma_dos_resultados_e_contam_as_provas(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        self.resultado(self.ana, self.prova2, 2, 70)
        self.resultado(self.lucas, self.prova1, 2, 90)
        ranking = calcular_ranking()
        self.assertEqual([(r['nome'], r['pontos'], r['provas']) for r in ranking],
                         [('Ana Lima', 170, 2), ('Lucas Medeiros', 90, 1)])
        self.assertEqual([r['pos'] for r in ranking], [1, 2])

    def test_atleta_sem_resultado_nao_aparece(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        nomes = [r['nome'] for r in calcular_ranking()]
        self.assertNotIn('Sem Resultado', nomes)

    def test_equipe_ou_avulso(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        self.resultado(self.lucas, self.prova1, 2, 90)
        ranking = {r['nome']: r['equipe'] for r in calcular_ranking()}
        self.assertEqual(ranking, {'Ana Lima': 'Serra Pedal', 'Lucas Medeiros': ''})
        self.assertContains(self.client.get(reverse('resultados:ranking')), 'Avulso')

    def test_filtro_por_modalidade_recalcula_as_posicoes(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        self.resultado(self.lucas, self.prova1, 2, 90)
        ciclismo = calcular_ranking('ciclismo')
        self.assertEqual([(r['nome'], r['pos']) for r in ciclismo], [('Lucas Medeiros', 1)])
        resposta = self.client.get(reverse('resultados:ranking') + '?modalidade=atletismo')
        self.assertContains(resposta, 'Ana Lima')
        self.assertNotContains(resposta, 'Lucas Medeiros')

    def test_modalidade_invalida_vira_ranking_geral(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        resposta = self.client.get(reverse('resultados:ranking') + '?modalidade=xyz')
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Ana Lima')

    def test_ranking_vazio_nao_da_erro(self):
        for url in ('', '?modalidade=ciclismo'):
            resposta = self.client.get(reverse('resultados:ranking') + url)
            self.assertEqual(resposta.status_code, 200)
            self.assertContains(resposta, 'Nenhum atleta com resultados')

    def test_lancar_e_excluir_resultado_muda_o_ranking(self):
        self.entrar()
        self.client.post(reverse('resultados:novo'), self.dados())
        self.assertEqual([r['nome'] for r in calcular_ranking()], ['Ana Lima'])
        self.client.post(reverse('resultados:excluir', args=[Resultado.objects.get().pk]))
        self.assertEqual(calcular_ranking(), [])

    def test_excluir_prova_tira_os_pontos_do_ranking(self):
        self.resultado(self.ana, self.prova1, 1, 100)
        self.resultado(self.ana, self.prova2, 1, 50)
        self.prova1.delete()
        self.assertEqual(calcular_ranking()[0]['pontos'], 50)