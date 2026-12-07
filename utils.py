import uuid
import logging
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user
from app import db
from models import Notification

logger = logging.getLogger(__name__)

def requires_role(roles):
    """
    Decorator to require specific roles for a route
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role not in roles:
                flash('You do not have permission to access that page.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def generate_order_number():
    """
    Generate a unique order number
    """
    return f"ORD-{uuid.uuid4().hex[:8].upper()}"

def notify_user(user_id, message, related_order_id=None):
    """
    Create a notification for a user
    """
    try:
        notification = Notification(
            user_id=user_id,
            message=message,
            related_order_id=related_order_id
        )
        db.session.add(notification)
        db.session.commit()
        logger.info(f"Notification created for user {user_id}: {message}")
        return True
    except Exception as e:
        logger.error(f"Error creating notification: {str(e)}")
        db.session.rollback()
        return False

def check_stock_availability(user_id, product_id, quantity_needed):
    """
    Check if a user has enough stock of a product
    """
    from models import Inventory
    
    inventory = Inventory.query.filter_by(
        user_id=user_id,
        product_id=product_id
    ).first()
    
    if not inventory:
        return False
    
    return inventory.quantity >= quantity_needed
