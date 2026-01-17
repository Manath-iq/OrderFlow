import time
from celery.utils.log import get_task_logger
from src.core.celery_app import celery_app

logger = get_task_logger(__name__)


@celery_app.task
def send_order_confirmation(order_id: int):
    """Send order confirmation email (simulated)."""
    logger.info(f"Preparing to send confirmation for order ID: {order_id}")
    time.sleep(2)
    logger.info(f"EMAIL SENT to user for order {order_id}: 'Thank you for your order!'")
    return f"Confirmation sent for order {order_id}"
