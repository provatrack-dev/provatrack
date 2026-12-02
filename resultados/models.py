from django.db import models


class Resultado(models.Model):
    atleta = models.ForeignKey('atletas.Atleta', on_delete=models.CASCADE, related_name='resultados')
    prova = models.ForeignKey('provas.Prova', on_delete=models.CASCADE, related_name='resultados')
    posicao = models.PositiveIntegerField('posição')
    tempo = models.DurationField()
    pontos = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['prova', 'posicao']
        constraints = [
            # Um atleta só pode ter um resultado por prova.
            models.UniqueConstraint(fields=['atleta', 'prova'], name='resultado_unico_por_atleta_e_prova'),
        ]

    def __str__(self):
        return f'{self.atleta} em {self.prova}: {self.posicao}º lugar'

    @staticmethod
    def formatar_tempo(tempo):
        # timedelta -> "hh:mm:ss"
        segundos = int(tempo.total_seconds())
        horas, resto = divmod(segundos, 3600)
        minutos, segundos = divmod(resto, 60)
        return f'{horas:02d}:{minutos:02d}:{segundos:02d}'

    @property
    def tempo_formatado(self):
        return self.formatar_tempo(self.tempo)