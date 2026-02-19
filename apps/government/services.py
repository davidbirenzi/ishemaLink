import uuid
import xmltodict
from decimal import Decimal
from typing import Dict
from datetime import datetime

class RRAConnector:
    def sign_receipt(self, amount: Decimal, transaction_id: str) -> Dict:
        signature = f"EBM-{uuid.uuid4().hex[:12].upper()}"
        return {
            'signature': signature,
            'timestamp': datetime.now().isoformat(),
            'amount': str(amount),
            'transaction_id': transaction_id,
            'tax_authority': 'RRA'
        }
    
    def generate_customs_manifest(self, shipment) -> str:
        manifest_data = {
            'CustomsManifest': {
                '@xmlns': 'urn:eac:customs:manifest',
                'ManifestID': str(uuid.uuid4()),
                'ShipmentDetails': {
                    'TrackingCode': shipment.tracking_code,
                    'Origin': f"{shipment.origin_district}, Rwanda",
                    'Destination': f"{shipment.destination_country}",
                    'CargoType': shipment.cargo_type,
                    'Weight': str(shipment.cargo_weight),
                    'DeclaredValue': str(shipment.cargo_value),
                },
                'ExportDate': datetime.now().isoformat(),
                'Exporter': {
                    'Name': shipment.sender.get_full_name(),
                    'NID': shipment.sender.nid,
                }
            }
        }
        return xmltodict.unparse(manifest_data, pretty=True)

class RURAConnector:
    def verify_license(self, license_number: str) -> bool:
        valid_licenses = {
            'DL001': True,
            'DL002': True,
            'DL003': False,
        }
        return valid_licenses.get(license_number, True)
    
    def check_vehicle_insurance(self, plate_number: str) -> Dict:
        return {
            'plate': plate_number,
            'insured': True,
            'expiry': '2025-12-31',
            'provider': 'SONARWA'
        }
