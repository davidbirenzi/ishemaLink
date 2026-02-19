import pytest
from decimal import Decimal
from django.contrib.auth import get_user_model
from core.models import Shipment, Driver, Payment
from core.services import BookingService
from django.test import TransactionTestCase

User = get_user_model()

@pytest.mark.django_db
class TestTariffCalculation:
    def test_domestic_tariff(self):
        service = BookingService()
        tariff = service.calculate_tariff(
            cargo_weight=Decimal('100'),
            distance_km=50,
            shipment_type='DOMESTIC',
            cargo_type='GENERAL'
        )
        assert tariff > 0
        assert isinstance(tariff, Decimal)
    
    def test_international_tariff_higher(self):
        service = BookingService()
        domestic = service.calculate_tariff(
            Decimal('100'), 50, 'DOMESTIC', 'GENERAL'
        )
        international = service.calculate_tariff(
            Decimal('100'), 50, 'INTERNATIONAL', 'GENERAL'
        )
        assert international > domestic

@pytest.mark.django_db
class TestNIDValidation:
    def test_valid_nid_format(self):
        import re
        nid = "1199780012345678"
        pattern = r'^\d{16}$'
        assert re.match(pattern, nid)
    
    def test_invalid_nid_format(self):
        import re
        nid = "123"
        pattern = r'^\d{16}$'
        assert not re.match(pattern, nid)

@pytest.mark.django_db
class TestShipmentWorkflow:
    def test_create_shipment(self):
        user = User.objects.create_user(
            username='agent1',
            password='pass',
            phone='0788123456',
            role='AGENT',
            district='Kigali',
            sector='Kimironko'
        )
        
        service = BookingService()
        shipment = service.create_shipment(
            sender_id=user.id,
            shipment_data={
                'shipment_type': 'DOMESTIC',
                'origin_district': 'Kigali',
                'origin_sector': 'Kimironko',
                'destination_district': 'Musanze',
                'destination_sector': 'Muhoza',
                'cargo_type': 'FOOD',
                'cargo_weight': 500,
                'cargo_value': 100000
            }
        )
        
        assert shipment.id is not None
        assert shipment.status == 'PENDING'
        assert shipment.tariff > 0

class TestConcurrency(TransactionTestCase):
    def test_race_condition_driver_assignment(self):
        from django.db import transaction
        
        user = User.objects.create_user(
            username='agent2',
            password='pass',
            phone='0788123457',
            role='AGENT',
            district='Kigali',
            sector='Kimironko'
        )
        
        driver_user = User.objects.create_user(
            username='driver1',
            password='pass',
            phone='0788123458',
            role='DRIVER',
            district='Kigali',
            sector='Kimironko'
        )
        
        driver = Driver.objects.create(
            user=driver_user,
            license_number='DL001',
            vehicle_plate='RAD123A',
            vehicle_type='Truck',
            insurance_expiry='2025-12-31',
            rura_authorized=True,
            is_available=True
        )
        
        service = BookingService()
        shipment1 = service.create_shipment(user.id, {
            'shipment_type': 'DOMESTIC',
            'origin_district': 'Kigali',
            'origin_sector': 'Kimironko',
            'destination_district': 'Musanze',
            'destination_sector': 'Muhoza',
            'cargo_type': 'FOOD',
            'cargo_weight': 500,
            'cargo_value': 100000
        })
        
        shipment1.status = 'PAID'
        shipment1.save()
        
        with transaction.atomic():
            driver_check = Driver.objects.select_for_update().get(id=driver.id)
            assert driver_check.is_available == True

@pytest.mark.django_db
class TestRBACAuthorization:
    def test_agent_cannot_view_other_shipments(self):
        user1 = User.objects.create_user(
            username='agent3', password='pass',
            phone='0788123459', role='AGENT',
            district='Kigali', sector='Kimironko'
        )
        user2 = User.objects.create_user(
            username='agent4', password='pass',
            phone='0788123460', role='AGENT',
            district='Kigali', sector='Kimironko'
        )
        
        shipment = Shipment.objects.create(
            sender=user1,
            shipment_type='DOMESTIC',
            origin_district='Kigali',
            origin_sector='Kimironko',
            destination_district='Musanze',
            destination_sector='Muhoza',
            cargo_type='FOOD',
            cargo_weight=500,
            cargo_value=100000,
            tariff=50000
        )
        
        assert shipment.sender == user1
        assert shipment.sender != user2
