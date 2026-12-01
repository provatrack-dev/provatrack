from django.db import models


class Equipe(models.Model):
    MODALIDADES = [
        ('ciclismo', 'Ciclismo'),
        ('atletismo', 'Atletismo'),
        ('ambas', 'Ambas'),
    ]

    nome = models.CharField(max_length=100)
    sigla = models.CharField(max_length=10, blank=True)
    cidade = models.CharField(max_length=100, blank=True)
    uf = models.CharField('UF', max_length=2, blank=True)
    modalidade = models.CharField(max_length=10, choices=MODALIDADES, default='ambas')

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return self.nome

    @property
    def cidade_uf(self):
        # Mostra "Cidade/UF"; se faltar um dos dois, mostra só o que existe.
        return '/'.join(parte for parte in (self.cidade, self.uf) if parte)