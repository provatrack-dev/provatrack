from django import forms

from .models import Prova


class ProvaForm(forms.ModelForm):
    data = forms.DateField(
        label='Data',
        input_formats=['%d/%m/%Y', '%Y-%m-%d'],
        widget=forms.DateInput(format='%d/%m/%Y', attrs={'class': 'campo', 'placeholder': 'dd/mm/aaaa'}),
    )
    distancia_km = forms.DecimalField(
        label='Distância (km)',
        max_digits=6,
        decimal_places=2,
        localize=True,
        widget=forms.TextInput(attrs={'class': 'campo', 'placeholder': 'Ex.: 21,1'}),
        error_messages={'required': 'Informe a distância da prova.'},
    )

    class Meta:
        model = Prova
        fields = ['nome', 'modalidade', 'data', 'local', 'distancia_km', 'status']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'campo'}),
            'modalidade': forms.Select(attrs={'class': 'campo'}),
            'local': forms.TextInput(attrs={'class': 'campo', 'placeholder': 'Ex.: Caicó, RN'}),
            'status': forms.Select(attrs={'class': 'campo'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Textos das opções iguais aos do protótipo.
        self.fields['modalidade'].choices = [('', 'Selecione')] + list(Prova.Modalidade.choices)
        self.fields['status'].choices = [
            (Prova.Status.ABERTA, 'Inscrições abertas'),
            (Prova.Status.ANDAMENTO, 'Em andamento'),
            (Prova.Status.ENCERRADA, 'Encerrada'),
        ]

    def clean_nome(self):
        return self.cleaned_data['nome'].strip()

    def clean_distancia_km(self):
        distancia = self.cleaned_data['distancia_km']
        if distancia <= 0:
            raise forms.ValidationError('A distância deve ser maior que zero.')
        return distancia