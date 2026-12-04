from datetime import date

from django import forms

from equipes.models import Equipe

from .models import Atleta


class AtletaForm(forms.ModelForm):
    data_nascimento = forms.DateField(
        label='Data de nascimento',
        required=False,
        input_formats=['%d/%m/%Y', '%Y-%m-%d'],
        widget=forms.DateInput(format='%d/%m/%Y', attrs={'placeholder': 'dd/mm/aaaa'}),
    )

    class Meta:
        model = Atleta
        fields = ['nome', 'data_nascimento', 'sexo', 'cidade', 'modalidade', 'equipe']
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome completo do atleta'}),
            'cidade': forms.TextInput(attrs={'placeholder': 'Ex.: Pau dos Ferros'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Textos das opções iguais aos do protótipo.
        self.fields['sexo'].choices = [('', 'Selecione')] + Atleta.SEXOS
        self.fields['modalidade'].choices = [('', 'Selecione')] + Atleta.MODALIDADES
        self.fields['equipe'].empty_label = 'Sem equipe (atleta avulso)'
        self.fields['equipe'].queryset = Equipe.objects.all()

    def clean_nome(self):
        return self.cleaned_data['nome'].strip()

    def clean_data_nascimento(self):
        nascimento = self.cleaned_data['data_nascimento']
        if nascimento and nascimento > date.today():
            raise forms.ValidationError('A data de nascimento não pode estar no futuro.')
        return nascimento