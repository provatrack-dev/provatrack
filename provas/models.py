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

    @property
    def distancia_formatada(self):
        # 80.00 -> "80 km"; 21.10 -> "21,1 km"
        numero = format(self.distancia_km.normalize(), 'f').replace('.', ',')
        return f'{numero} km'

    @property
    def status_texto(self):
        # Texto da tela: o protótipo mostra "Inscrições abertas" no lugar de "Aberta".
        if self.status == self.Status.ABERTA:
            return 'Inscrições abertas'
        return self.get_status_display()