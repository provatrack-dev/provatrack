from django.contrib import admin

from .models import Equipe


@admin.register(Equipe)
class EquipeAdmin(admin.ModelAdmin):
    list_display = ('nome', 'sigla', 'cidade', 'uf', 'modalidade')
    list_filter = ('modalidade',)
    search_fields = ('nome', 'sigla')