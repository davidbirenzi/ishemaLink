from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

class User(AbstractUser):
    ROLE_CHOICES = [
        ('AGENT', 'Agent'),
        ('DRIVER', 'Driver'),
        ('ADMIN', 'Admin'),
        ('EXPORTER', 'Exporter'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, unique=True)
    nid = models.CharField(max_length=16, unique=True, null=True, blank=True)
    district = models.CharField(max_length=50)
    sector = models.CharField(max_length=50)
    is_verified = models.BooleanField(default=False)

class Driver(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    license_number = models.CharField(max_length=20, unique=True)
    vehicle_plate = models.CharField(max_length=10)
    vehicle_type = models.CharField(max_length=50)
    insurance_expiry = models.DateField()
    rura_authorized = models.BooleanField(default=False)
    current_location_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True)
    current_location_lng = models.DecimalField(max_digits=9, decimal_places=6, null=True)
    is_available = models.BooleanField(default=True)

class Shipment(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Payment'),
        ('PAID', 'Paid'),
        ('ASSIGNED', 'Driver Assigned'),
        ('IN_TRANSIT', 'In Transit'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    TYPE_CHOICES = [
        ('DOMESTIC', 'Domestic'),
        ('INTERNATIONAL', 'International'),
    ]
    
    tracking_code = models.CharField(max_length=20, unique=True, default=uuid.uuid4)
    shipment_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_shipments')
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True)
    
    origin_district = models.CharField(max_length=50)
    origin_sector = models.CharField(max_length=50)
    destination_district = models.CharField(max_length=50)
    destination_sector = models.CharField(max_length=50)
    destination_country = models.CharField(max_length=50, null=True, blank=True)
    
    cargo_type = models.CharField(max_length=50)
    cargo_weight = models.DecimalField(max_digits=10, decimal_places=2)
    cargo_value = models.DecimalField(max_digits=12, decimal_places=2)
    
    tariff = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    pickup_time = models.DateTimeField(null=True, blank=True)
    delivery_time = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    ebm_signature = models.CharField(max_length=255, null=True, blank=True)
    customs_manifest = models.TextField(null=True, blank=True)

class Payment(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    PROVIDER_CHOICES = [
        ('MTN', 'MTN Mobile Money'),
        ('AIRTEL', 'Airtel Money'),
    ]
    
    transaction_id = models.CharField(max_length=50, unique=True, default=uuid.uuid4)
    shipment = models.OneToOneField(Shipment, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES)
    phone_number = models.CharField(max_length=15)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    provider_reference = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
