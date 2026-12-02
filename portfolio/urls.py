from django.urls import path

from . import views

app_name = 'portfolio'

urlpatterns = [
    path('', views.home, name='home'),
    path('projects.json', views.projects_json, name='projects_json'),
    path('idioma/<str:lang>/', views.set_language, name='set_language'),
    path('sobremim/', views.sobremim, name='sobremim'),
    path('sistemasolar/', views.sistemasolar, name='sistemasolar'),
    path('versoes/<slug:version>/', views.legacy_version_serve, {'subpath': ''}, name='legacy_version_root'),
    path('versoes/<slug:version>/<path:subpath>', views.legacy_version_serve, name='legacy_version_file'),
    path('<slug:slug>/', views.slug_detail, name='slug_detail'),
]
