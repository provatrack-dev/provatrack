from django.urls import path

from . import views

app_name = 'equipes'

urlpatterns = [
    path('', views.equipe_lista, name='lista'),
    path('nova/', views.equipe_form, name='nova'),
]