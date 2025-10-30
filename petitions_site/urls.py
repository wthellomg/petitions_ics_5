# petitions_site/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Built-in auth routes: /login, /logout, /password_change, etc.
    path('', include('django.contrib.auth.urls')),

    # App routes
    path('', include('petitions.urls')),
]
