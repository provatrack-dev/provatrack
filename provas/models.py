from django.db import models


class Prova(models.Model):
    class Modalidade(models.TextChoices):
        CICLISMO = 'ciclismo', 'Ciclismo'
        ATLETISMO = 'atletismo', 'Atletismo'

    class Status(models.TextChoices):
        ABERTA = 'aberta', 'Aberta'
        ANDAMENTO = 'andamento', 'Em andamento'
        ENCERRADA = 'encerrada', 'Encerrada'

    nome = models.CharField(max_length=150)
    modalidade = models.CharField(max_length=10, choices=Modalidade.choices)
    data = models.DateField()
    local = models.CharField(max_length=150)
    distancia_km = models.DecimalField('distância (km)', max_digits=6, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ABERTA)
    descricao = models.TextField('descrição', blank=True)

    class Meta:
        ordering = ['-data']

    def __str__(self):
        return self.nome