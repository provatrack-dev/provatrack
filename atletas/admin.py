from django.contrib import admin

from .models import Atleta


@admin.register(Atleta)
class AtletaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'sexo', 'modalidade', 'cidade', 'equipe')
    list_filter = ('modalidade', 'sexo', 'equipe')
    search_fields = ('nome', 'cidade')