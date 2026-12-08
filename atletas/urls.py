from django.urls import path

from . import views

app_name = 'atletas'

urlpatterns = [
    path('', views.atleta_lista, name='lista'),
    path('novo/', views.atleta_form, name='novo'),
    path('<int:pk>/editar/', views.atleta_editar, name='editar'),
     path('<int:pk>/excluir/', views.atleta_excluir, name='excluir'),
]