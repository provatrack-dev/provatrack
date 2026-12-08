from django.urls import path

from . import views

app_name = 'resultados'

urlpatterns = [
    path('', views.resultado_lista, name='lista'),
    path('novo/', views.resultado_form, name='novo'),
    path('ranking/', views.ranking_geral, name='ranking'),
    path('<int:pk>/editar/', views.resultado_editar, name='editar'),
    path('<int:pk>/excluir/', views.resultado_excluir, name='excluir'),
]