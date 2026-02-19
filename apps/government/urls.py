from django.urls import path
from apps.government import views

urlpatterns = [
    path('ebm/sign-receipt/', views.sign_receipt, name='ebm-sign'),
    path('rura/verify-license/<str:license_no>/', views.verify_license, name='verify-license'),
    path('customs/generate-manifest/', views.generate_manifest, name='generate-manifest'),
    path('audit/access-log/', views.audit_log, name='audit-log'),
]
