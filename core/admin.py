from django.contrib import admin
from core.models import User, Driver, Shipment, Payment

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'phone', 'district', 'is_verified']
    list_filter = ['role', 'is_verified', 'district']
    search_fields = ['username', 'email', 'phone', 'nid']

@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ['user', 'license_number', 'vehicle_plate', 'is_available', 'rura_authorized']
    list_filter = ['is_available', 'rura_authorized']
    search_fields = ['license_number', 'vehicle_plate']

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ['tracking_code', 'sender', 'status', 'shipment_type', 'tariff', 'created_at']
    list_filter = ['status', 'shipment_type', 'cargo_type', 'created_at']
    search_fields = ['tracking_code', 'sender__username']
    readonly_fields = ['tracking_code', 'created_at', 'updated_at']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'shipment', 'amount', 'provider', 'status', 'created_at']
    list_filter = ['status', 'provider', 'created_at']
    search_fields = ['transaction_id', 'shipment__tracking_code']
    readonly_fields = ['transaction_id', 'created_at']
