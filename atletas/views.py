from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from equipes.models import Equipe

from .forms import AtletaForm
from .models import Atleta


def atleta_lista(request):
    atletas = Atleta.objects.select_related('equipe')
    contexto = {
        'atletas': atletas,
        'mostrando': atletas.count(),
        'total': atletas.count(),
        'equipes': Equipe.objects.all(),
    }
    return render(request, 'atletas/lista.html', contexto)


@login_required
def atleta_form(request):
    if request.method == 'POST':
        form = AtletaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Atleta cadastrado com sucesso!')
            return redirect('atletas:lista')
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = AtletaForm()
    return render(request, 'atletas/form.html', {'form': form})


@login_required
def atleta_editar(request, pk):
    atleta = get_object_or_404(Atleta, pk=pk)
    if request.method == 'POST':
        form = AtletaForm(request.POST, instance=atleta)
        if form.is_valid():
            form.save()
            messages.success(request, 'Atleta atualizado com sucesso!')
            return redirect('atletas:lista')
        messages.error(request, 'Não foi possível salvar. Corrija os campos indicados.')
    else:
        form = AtletaForm(instance=atleta)
    return render(request, 'atletas/form.html', {'form': form, 'atleta': atleta})

@login_required
def atleta_excluir(request, pk):
    atleta = get_object_or_404(Atleta, pk=pk)
    if request.method == 'POST':
        nome = atleta.nome
        atleta.delete()
        messages.success(request, f'Atleta "{nome}" excluído com sucesso!')
        return redirect('atletas:lista')
    contexto = {'atleta': atleta, 'qtd_resultados': atleta.resultados.count()}
    return render(request, 'atletas/confirmar_exclusao.html', contexto)