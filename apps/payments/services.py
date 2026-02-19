import uuid
import requests
from typing import Dict
from decimal import Decimal
from django.conf import settings
from decouple import config

class MomoService:
    def __init__(self):
        self.mtn_api_url = config('MTN_MOMO_API', default='http://localhost:8001/mtn')
        self.airtel_api_url = config('AIRTEL_MONEY_API', default='http://localhost:8001/airtel')
        self.callback_url = config('MOMO_CALLBACK_URL', default='http://localhost:8000/api/payments/webhook/')
    
    def initiate_payment(self, amount: Decimal, phone: str, 
                        provider: str, reference: str) -> Dict:
        transaction_id = str(uuid.uuid4())
        
        payload = {
            'amount': str(amount),
            'phone': phone,
            'reference': reference,
            'transaction_id': transaction_id,
            'callback_url': self.callback_url
        }
        
        if provider == 'MTN':
            api_url = f"{self.mtn_api_url}/request-payment"
        elif provider == 'AIRTEL':
            api_url = f"{self.airtel_api_url}/request-payment"
        else:
            raise ValueError(f"Unsupported provider: {provider}")
        
        try:
            response = requests.post(api_url, json=payload, timeout=10)
            response.raise_for_status()
            return {
                'transaction_id': transaction_id,
                'status': 'INITIATED',
                'provider_response': response.json()
            }
        except requests.RequestException as e:
            return {
                'transaction_id': transaction_id,
                'status': 'FAILED',
                'error': str(e)
            }
    
    def verify_payment(self, transaction_id: str, provider: str) -> Dict:
        if provider == 'MTN':
            api_url = f"{self.mtn_api_url}/check-status/{transaction_id}"
        else:
            api_url = f"{self.airtel_api_url}/check-status/{transaction_id}"
        
        try:
            response = requests.get(api_url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            return {'status': 'UNKNOWN'}
