from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/auth/', include('apps.auth_module.urls')),
    path('api/shipments/', include('apps.domestic.urls')),
    path('api/international/', include('apps.international.urls')),
    path('api/payments/', include('apps.payments.urls')),
    path('api/tracking/', include('apps.tracking.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/gov/', include('apps.government.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
    path('api/admin/', include('apps.domestic.admin_urls')),
    path('api/health/', include('apps.domestic.health_urls')),
    path('api/ops/', include('apps.domestic.ops_urls')),
    path('api/test/', include('tests.test_urls')),
]
