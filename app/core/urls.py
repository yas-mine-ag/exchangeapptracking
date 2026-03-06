from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI

from core.auth import JWTAuth
from accounts.views import router as auth_router
from importateurs.views import importateur_router
from transitaire.views import transitaire_router 
from port_agent.views import port_agent_router
from driver.views import driver_router
from fleet.views import fleet_router
from partners.views import partner_router
from jobs.views import job_router

api = NinjaAPI(title="Maritime BDA API")



# Routes publiques — pas de auth
api.add_router("/auth/", auth_router)

# Routes protégées — JWT appliqué une seule fois ici
api.add_router("/importateurs/", importateur_router, auth=JWTAuth())
api.add_router("/transitaire/", transitaire_router, auth=JWTAuth())
api.add_router("/port-agents/", port_agent_router, auth=JWTAuth())
api.add_router("/drivers/", driver_router, auth=JWTAuth())
api.add_router("/fleet/", fleet_router, auth=JWTAuth())
api.add_router("/jobs/", job_router, auth=JWTAuth())
api.add_router("/partners/", partner_router, auth=JWTAuth())
urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/", api.urls),
]