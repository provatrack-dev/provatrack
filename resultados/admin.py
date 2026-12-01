from django.contrib import admin

from .models import Resultado


@admin.register(Resultado)
class ResultadoAdmin(admin.ModelAdmin):
    list_display = ('prova', 'posicao', 'atleta', 'tempo', 'pontos')
    list_filter = ('prova',)
    search_fields = ('atleta__nome', 'prova__nome')