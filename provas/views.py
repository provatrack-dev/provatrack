from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProvaForm
from .models import Prova


def prova_lista(request):
    provas = Prova.objects.all()
    contexto = {
        'provas': provas,
        'total': provas.count(),
        'abertas': provas.filter(status=Prova.Status.ABERTA).count(),
        'andamento': provas.filter(status=Prova.Status.ANDAMENTO).count(),
        'ciclismo': provas.filter(modalidade=Prova.Modalidade.CICLISMO).count(),
        'atletismo': provas.filter(modalidade=Prova.Modalidade.ATLETISMO).count(),
    }
    return render(request, 'provas/lista.html', contexto)


def prova_detalhe(request, pk):
    prova = get_object_or_404(Prova, pk=pk)
    resultados = prova.resultados.select_related('atleta__equipe')
    contexto = {
        'prova': prova,
        'resultados': resultados,
        'participantes': resultados.count(),
    }
    return render(request, 'provas/detalhe.html', contexto)


@login_required
def prova_form(request):
    if request.method == 'POST':
        form = ProvaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prova cadastrada com sucesso!')
            return redirect('provas:lista')
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = ProvaForm()
    return render(request, 'provas/form.html', {'form': form})


@login_required
def prova_editar(request, pk):
    prova = get_object_or_404(Prova, pk=pk)
    if request.method == 'POST':
        form = ProvaForm(request.POST, instance=prova)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prova atualizada com sucesso!')
            return redirect('provas:detalhe', pk=prova.pk)
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = ProvaForm(instance=prova)
    return render(request, 'provas/form.html', {'form': form, 'prova': prova})

@login_required
def prova_excluir(request, pk):
    prova = get_object_or_404(Prova, pk=pk)
    if request.method == 'POST':
        nome = prova.nome
        prova.delete()
        messages.success(request, f'Prova "{nome}" excluída com sucesso!')
        return redirect('provas:lista')
    contexto = {'prova': prova, 'qtd_resultados': prova.resultados.count()}
    return render(request, 'provas/confirmar_exclusao.html', contexto)