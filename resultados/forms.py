from datetime import timedelta

from django import forms

from atletas.models import Atleta
from provas.models import Prova

from .models import Resultado


class ResultadoForm(forms.ModelForm):
    class Meta:
        model = Resultado
        fields = ['prova', 'atleta', 'posicao', 'tempo', 'pontos']
        widgets = {
            'posicao': forms.TextInput(attrs={'placeholder': 'Ex.: 1'}),
            'tempo': forms.TextInput(attrs={'placeholder': 'hh:mm:ss'}),
            'pontos': forms.TextInput(attrs={'placeholder': 'Ex.: 100'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['prova'].empty_label = 'Selecione a prova'
        self.fields['atleta'].empty_label = 'Selecione o atleta'
        self.fields['prova'].queryset = Prova.objects.all()
        self.fields['atleta'].queryset = Atleta.objects.all()

    def clean_posicao(self):
        posicao = self.cleaned_data['posicao']
        if posicao < 1:
            raise forms.ValidationError('A posição deve ser 1 ou maior.')
        return posicao

    def clean_tempo(self):
        tempo = self.cleaned_data['tempo']
        if tempo <= timedelta(0):
            raise forms.ValidationError('Informe um tempo maior que zero, no formato hh:mm:ss.')
        return tempo

    def clean(self):
        dados = super().clean()
        prova = dados.get('prova')
        atleta = dados.get('atleta')
        if prova and atleta:
            # Regra de negócio RN01: um atleta só pode ter um resultado por prova.
            repetidos = Resultado.objects.filter(prova=prova, atleta=atleta).exclude(pk=self.instance.pk)
            if repetidos.exists():
                self.add_error('atleta', 'Este atleta já tem resultado lançado nesta prova.')
        return dados