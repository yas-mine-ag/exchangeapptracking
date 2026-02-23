from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI
from accounts.views import login, register # Import directly from accounts

api = NinjaAPI(title="Maritime BDA API")

# You add the paths here directly
api.add_router("/auth", "accounts.views.router") 

urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/", api.urls), # Everything goes through http://localhost:8000/api/
]