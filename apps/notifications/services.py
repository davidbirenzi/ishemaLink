from typing import Dict
from celery import shared_task
import logging

logger = logging.getLogger(__name__)

class NotificationService:
    def send_sms(self, phone: str, message: str) -> Dict:
        send_sms_async.delay(phone, message)
        return {'status': 'queued', 'phone': phone}
    
    def send_email(self, email: str, subject: str, body: str) -> Dict:
        send_email_async.delay(email, subject, body)
        return {'status': 'queued', 'email': email}
    
    def broadcast_to_drivers(self, message: str) -> Dict:
        broadcast_async.delay(message)
        return {'status': 'broadcasting'}

@shared_task
def send_sms_async(phone: str, message: str):
    logger.info(f"SMS to {phone}: {message}")
    return True

@shared_task
def send_email_async(email: str, subject: str, body: str):
    logger.info(f"Email to {email}: {subject}")
    return True

@shared_task
def broadcast_async(message: str):
    logger.info(f"Broadcasting: {message}")
    return True
