from django.urls import path

from . import views

app_name = 'api'

urlpatterns = [
    # Endpoints de autenticación con Token
    path('auth/login/', views.login_api, name='login'),
    path('auth/logout/', views.logout_api, name='logout'),
    # Endpoints CRUD de platos
    path('platos/', views.platos_collection, name='platos_collection'),
    path('platos/<int:pk>/', views.plato_detalle_api, name='plato_detalle'),
]
