from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EquipeForm
from .models import Equipe


def equipe_lista(request):
    equipes = Equipe.objects.annotate(qtd_atletas=Count('atletas'))
    contexto = {
        'equipes': equipes,
        'mostrando': equipes.count(),
        'total': equipes.count(),
    }
    return render(request, 'equipes/lista.html', contexto)


@login_required
def equipe_form(request):
    if request.method == 'POST':
        form = EquipeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Equipe cadastrada com sucesso!')
            return redirect('equipes:lista')
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = EquipeForm()
    return render(request, 'equipes/form.html', {'form': form})


@login_required
def equipe_editar(request, pk):
    equipe = get_object_or_404(Equipe, pk=pk)
    if request.method == 'POST':
        form = EquipeForm(request.POST, instance=equipe)
        if form.is_valid():
            form.save()
            messages.success(request, 'Equipe atualizada com sucesso!')
            return redirect('equipes:lista')
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = EquipeForm(instance=equipe)
    return render(request, 'equipes/form.html', {'form': form, 'equipe': equipe})

@login_required
def equipe_excluir(request, pk):
    equipe = get_object_or_404(Equipe, pk=pk)
    if request.method == 'POST':
        nome = equipe.nome
        equipe.delete()
        messages.success(request, f'Equipe "{nome}" excluída com sucesso!')
        return redirect('equipes:lista')
    contexto = {'equipe': equipe, 'qtd_atletas': equipe.atletas.count()}
    return render(request, 'equipes/confirmar_exclusao.html', contexto)