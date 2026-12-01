from django.contrib import admin

from .models import Prova


@admin.register(Prova)
class ProvaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'modalidade', 'data', 'local', 'distancia_km', 'status')
    list_filter = ('modalidade', 'status')
    search_fields = ('nome', 'local')