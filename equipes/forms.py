from django import forms

from .models import Equipe


class EquipeForm(forms.ModelForm):
    class Meta:
        model = Equipe
        fields = ['nome', 'sigla', 'modalidade', 'cidade', 'uf']
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome da equipe'}),
            'sigla': forms.TextInput(attrs={'placeholder': 'Ex.: SPE'}),
            'cidade': forms.TextInput(attrs={'placeholder': 'Ex.: Pau dos Ferros'}),
            'uf': forms.TextInput(attrs={'placeholder': 'RN'}),
        }

    def clean_nome(self):
        nome = self.cleaned_data['nome'].strip()
        # Não permite duas equipes com o mesmo nome (ignora maiúsculas e a própria equipe na edição).
        repetidas = Equipe.objects.filter(nome__iexact=nome).exclude(pk=self.instance.pk)
        if repetidas.exists():
            raise forms.ValidationError('Já existe uma equipe com esse nome.')
        return nome

    def clean_sigla(self):
        return self.cleaned_data['sigla'].strip().upper()

    def clean_uf(self):
        uf = self.cleaned_data['uf'].strip().upper()
        if uf and (len(uf) != 2 or not uf.isalpha()):
            raise forms.ValidationError('Informe a UF com 2 letras, por exemplo RN.')
        return uf