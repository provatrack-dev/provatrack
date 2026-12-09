from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from atletas.models import Atleta
from equipes.models import Equipe
from provas.models import Prova
from resultados.models import Resultado


class HomeTests(TestCase):
    def test_home_abre_sem_login(self):
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)

    def test_home_mostra_dados_do_banco(self):
        Equipe.objects.create(nome='Serra Pedal')
        atleta = Atleta.objects.create(nome='Lucas Medeiros', sexo='M', modalidade='ciclismo')
        aberta = Prova.objects.create(nome='Prova Aberta', modalidade='ciclismo', data=timezone.localdate(),
                                      local='Caicó, RN', distancia_km=40, status='aberta')
        Prova.objects.create(nome='Prova Antiga', modalidade='ciclismo', data=timezone.localdate(),
                             local='Caicó, RN', distancia_km=40, status='encerrada')
        Resultado.objects.create(atleta=atleta, prova=aberta, posicao=1, tempo=timedelta(hours=1), pontos=321)
        resposta = self.client.get(reverse('home'))
        self.assertContains(resposta, 'Prova Aberta')
        self.assertNotContains(resposta, 'Prova Antiga')  # encerradas não são "próximas"
        self.assertContains(resposta, 'Lucas Medeiros')
        self.assertContains(resposta, '321')
        self.assertEqual(resposta.context['total_atletas'], 1)
        self.assertEqual(resposta.context['total_equipes'], 1)
        self.assertEqual(resposta.context['total_proximas'], 1)

    def test_home_vazia_nao_da_erro(self):
        resposta = self.client.get(reverse('home'))
        self.assertContains(resposta, 'Nenhuma prova aberta')
        self.assertContains(resposta, 'Ainda não há resultados')


class LoginLogoutTests(TestCase):
    def setUp(self):
        User.objects.create_user('admin', password='senha123', first_name='Vitor')

    def test_credenciais_erradas_mostram_erro(self):
        resposta = self.client.post(reverse('login'), {'username': 'admin', 'password': 'errada'})
        self.assertContains(resposta, 'Usuário ou senha incorretos')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_credenciais_certas_levam_a_home_com_mensagem(self):
        resposta = self.client.post(reverse('login'), {'username': 'admin', 'password': 'senha123'}, follow=True)
        self.assertRedirects(resposta, reverse('home'))
        self.assertContains(resposta, 'Bem-vindo, Vitor!')
        self.assertContains(resposta, 'Olá, Vitor')

    def test_login_volta_para_a_pagina_pedida(self):
        resposta = self.client.post(reverse('login'), {'username': 'admin', 'password': 'senha123',
                                                       'next': reverse('equipes:nova')})
        self.assertRedirects(resposta, reverse('equipes:nova'))

    def test_next_para_site_externo_e_ignorado(self):
        resposta = self.client.post(reverse('login'), {'username': 'admin', 'password': 'senha123',
                                                       'next': 'https://exemplo.com'})
        self.assertRedirects(resposta, reverse('home'))

    def test_visitante_ve_entrar_e_logado_ve_sair(self):
        self.assertContains(self.client.get(reverse('home')), 'Entrar')
        self.client.login(username='admin', password='senha123')
        resposta = self.client.get(reverse('home'))
        self.assertContains(resposta, 'Sair')
        self.assertNotContains(resposta, '>Entrar<')

    def test_logout_so_funciona_por_post(self):
        self.client.login(username='admin', password='senha123')
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

    def test_depois_de_sair_a_rota_protegida_pede_login(self):
        self.client.login(username='admin', password='senha123')
        resposta = self.client.post(reverse('logout'), follow=True)
        self.assertRedirects(resposta, reverse('home'))
        self.assertContains(resposta, 'Você saiu do sistema.')
        url = reverse('provas:nova')
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')


class PaginasPublicasTests(TestCase):
    def test_paginas_publicas_abrem_sem_login(self):
        for nome in ('home', 'login', 'equipes:lista', 'atletas:lista', 'provas:lista',
                     'resultados:lista', 'resultados:ranking'):
            with self.subTest(pagina=nome):
                self.assertEqual(self.client.get(reverse(nome)).status_code, 200)

    @override_settings(DEBUG=False)
    def test_pagina_inexistente_da_404(self):
        resposta = self.client.get('/essa-pagina-nao-existe/')
        self.assertEqual(resposta.status_code, 404)
        self.assertTemplateUsed(resposta, '404.html')