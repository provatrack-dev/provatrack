from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render

from atletas.models import Atleta
from equipes.models import Equipe
from provas.models import Prova
from resultados.ranking import calcular_ranking


def home(request):
    proximas = Prova.objects.exclude(status=Prova.Status.ENCERRADA)
    contexto = {
        'total_proximas': proximas.count(),
        'total_atletas': Atleta.objects.count(),
        'total_equipes': Equipe.objects.count(),
        'proximas_provas': proximas.order_by('data')[:4],
        'top3': calcular_ranking()[:3],
    }
    return render(request, 'home.html', contexto)


class LoginComMensagem(LoginView):
    template_name = 'login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        usuario = form.get_user()
        messages.success(self.request, f'Bem-vindo, {usuario.first_name or usuario.username}!')
        return super().form_valid(form)


class LogoutComMensagem(LogoutView):
    def post(self, request, *args, **kwargs):
        resposta = super().post(request, *args, **kwargs)
        messages.success(request, 'Você saiu do sistema.')
        return resposta