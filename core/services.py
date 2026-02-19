from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from typing import Dict, Optional
from core.models import Shipment, Driver, Payment
from apps.payments.services import MomoService
from apps.notifications.services import NotificationService
from apps.government.services import RRAConnector, RURAConnector

class BookingService:
    def __init__(self):
        self.momo_service = MomoService()
        self.notification_service = NotificationService()
        self.rra_connector = RRAConnector()
        self.rura_connector = RURAConnector()
    
    def calculate_tariff(self, cargo_weight: Decimal, distance_km: int, 
                        shipment_type: str, cargo_type: str) -> Decimal:
        base_rate = Decimal('500')  # RWF per km
        weight_multiplier = Decimal('1.0') + (cargo_weight / Decimal('1000'))
        
        if shipment_type == 'INTERNATIONAL':
            base_rate *= Decimal('2.5')
        
        if cargo_type in ['PERISHABLE', 'FOOD']:
            base_rate *= Decimal('1.2')
        
        tariff = base_rate * distance_km * weight_multiplier
        return tariff.quantize(Decimal('0.01'))
    
    @transaction.atomic
    def create_shipment(self, sender_id: int, shipment_data: Dict) -> Shipment:
        distance = self._calculate_distance(
            shipment_data['origin_district'],
            shipment_data['destination_district']
        )
        
        tariff = self.calculate_tariff(
            Decimal(str(shipment_data['cargo_weight'])),
            distance,
            shipment_data['shipment_type'],
            shipment_data['cargo_type']
        )
        
        shipment = Shipment.objects.create(
            sender_id=sender_id,
            tariff=tariff,
            **shipment_data
        )
        
        return shipment
    
    @transaction.atomic
    def process_payment_and_assign(self, shipment_id: int, 
                                   payment_data: Dict) -> Dict:
        shipment = Shipment.objects.select_for_update().get(id=shipment_id)
        
        if shipment.status != 'PENDING':
            raise ValueError(f"Shipment already {shipment.status}")
        
        payment_result = self.momo_service.initiate_payment(
            amount=shipment.tariff,
            phone=payment_data['phone_number'],
            provider=payment_data['provider'],
            reference=str(shipment.tracking_code)
        )
        
        payment = Payment.objects.create(
            shipment=shipment,
            amount=shipment.tariff,
            provider=payment_data['provider'],
            phone_number=payment_data['phone_number'],
            provider_reference=payment_result['transaction_id']
        )
        
        return {
            'shipment_id': shipment.id,
            'payment_id': payment.id,
            'transaction_id': payment.transaction_id,
            'status': 'PAYMENT_INITIATED'
        }
    
    @transaction.atomic
    def confirm_payment_and_dispatch(self, payment_id: int) -> Dict:
        payment = Payment.objects.select_related('shipment').get(id=payment_id)
        shipment = payment.shipment
        
        payment.status = 'SUCCESS'
        payment.completed_at = timezone.now()
        payment.save()
        
        ebm_result = self.rra_connector.sign_receipt(
            amount=payment.amount,
            transaction_id=payment.transaction_id
        )
        shipment.ebm_signature = ebm_result['signature']
        
        available_driver = self._find_available_driver(shipment)
        if not available_driver:
            raise ValueError("No available drivers")
        
        license_valid = self.rura_connector.verify_license(
            available_driver.license_number
        )
        if not license_valid:
            raise ValueError("Driver license not valid")
        
        shipment.driver = available_driver
        shipment.status = 'ASSIGNED'
        shipment.save()
        
        available_driver.is_available = False
        available_driver.save()
        
        self.notification_service.send_sms(
            phone=shipment.sender.phone,
            message=f"Driver assigned for {shipment.tracking_code}. Pickup soon."
        )
        
        if shipment.shipment_type == 'INTERNATIONAL':
            customs_manifest = self.rra_connector.generate_customs_manifest(shipment)
            shipment.customs_manifest = customs_manifest
            shipment.save()
            
            self.notification_service.send_email(
                email=shipment.sender.email,
                subject="Customs Documentation",
                body=f"Manifest: {customs_manifest}"
            )
        
        return {
            'shipment_id': shipment.id,
            'driver_id': available_driver.id,
            'status': 'DISPATCHED'
        }
    
    @transaction.atomic
    def handle_payment_failure(self, payment_id: int):
        payment = Payment.objects.select_related('shipment').get(id=payment_id)
        payment.status = 'FAILED'
        payment.save()
        
        shipment = payment.shipment
        shipment.status = 'CANCELLED'
        shipment.save()
    
    def _calculate_distance(self, origin: str, destination: str) -> int:
        distances = {
            ('Kigali', 'Kigali'): 15,
            ('Kigali', 'Musanze'): 90,
            ('Kigali', 'Rubavu'): 150,
            ('Kigali', 'Huye'): 135,
            ('Musanze', 'Rubavu'): 70,
        }
        return distances.get((origin, destination), 100)
    
    def _find_available_driver(self, shipment: Shipment) -> Optional[Driver]:
        return Driver.objects.filter(
            is_available=True,
            rura_authorized=True
        ).first()
