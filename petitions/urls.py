# petitions/urls.py
from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('petitions/<int:pid>/', views.detail, name='petition_detail'),
    path('search/', views.search, name='search'),
    path('api/petitions/', views.api_list, name='api_list'),

    # CRUD (only for authenticated users)
    path('petitions/create/', views.petition_create, name='petition_create'),
    path('petitions/<int:pid>/edit/', views.petition_update, name='petition_update'),
    path('petitions/<int:pid>/delete/', views.petition_delete, name='petition_delete'),

    # Sign (also require login to demonstrate auth usage)
    path('petitions/<int:pid>/sign/', views.signature_create, name='signature_create'),

    # Simple static page via TemplateView
    path('about/', TemplateView.as_view(template_name='about.html'), name='about'),

    # Registration (signup)
    path('signup/', views.signup, name='signup'),
]
