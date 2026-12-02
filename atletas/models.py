from django.db import models


class Atleta(models.Model):
    SEXOS = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]
    MODALIDADES = [
        ('ciclismo', 'Ciclismo'),
        ('atletismo', 'Atletismo'),
    ]

    nome = models.CharField(max_length=150)
    data_nascimento = models.DateField('data de nascimento', null=True, blank=True)
    sexo = models.CharField(max_length=1, choices=SEXOS)
    cidade = models.CharField(max_length=100, blank=True)
    modalidade = models.CharField(max_length=10, choices=MODALIDADES)
    # Atleta avulso: sem equipe. Se a equipe for apagada, o atleta continua existindo.
    equipe = models.ForeignKey(
        'equipes.Equipe',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='atletas',
    )

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return self.nome

    @property
    def iniciais(self):
        # Primeira letra do primeiro e do último nome (ex.: Ana Beatriz Lima -> AL).
        partes = self.nome.split()
        if len(partes) == 1:
            return partes[0][:2].upper()
        return (partes[0][0] + partes[-1][0]).upper()