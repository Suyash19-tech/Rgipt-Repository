from django.contrib import admin
from django.urls import path, include

# --- Add these new imports ---
from django.contrib.auth import views as auth_views
from repository import views as repository_views # Import your app's views

# Imports for serving media files during development
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # --- URLS FOR REGISTRATION, LOGIN, and LOGOUT ---
    path('register/', repository_views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='repository/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='repository/logout.html'), name='logout'),

    # This line connects to all your repository-specific URLs (like /upload/, /search/, etc.)
    path('repo/', include('repository.urls')),
]

# This is the crucial part that allows user-uploaded images to be displayed
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

