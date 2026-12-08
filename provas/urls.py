from django.urls import path

from . import views

app_name = 'provas'

urlpatterns = [
    path('', views.prova_lista, name='lista'),
    path('nova/', views.prova_form, name='nova'),
    path('<int:pk>/', views.prova_detalhe, name='detalhe'),
    path('<int:pk>/editar/', views.prova_editar, name='editar'),
    path('<int:pk>/excluir/', views.prova_excluir, name='excluir'),
]