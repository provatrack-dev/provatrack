from django.urls import path

from . import views

app_name = 'equipes'

urlpatterns = [
    path('', views.equipe_lista, name='lista'),
    path('nova/', views.equipe_form, name='nova'),
    path('<int:pk>/editar/', views.equipe_editar, name='editar'),
    path('<int:pk>/excluir/', views.equipe_excluir, name='excluir'),
]