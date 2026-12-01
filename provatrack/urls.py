from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('atletas/', include('atletas.urls')),
    path('equipes/', include('equipes.urls')),
    path('provas/', include('provas.urls')),
    path('resultados/', include('resultados.urls')),
]