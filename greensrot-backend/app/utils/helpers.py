import bcrypt
import jwt
import secrets
import string
from datetime import datetime, timedelta
from flask import current_app, url_for
from flask_mail import Message
import re

def hash_password(password):
    """Hash a password for storing"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password, hashed):
    """Verify a stored password against one provided by user"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def generate_email_token(email):
    """Generate email verification token"""
    payload = {
        'email': email,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')

def decode_email_token(token):
    """Decode email verification token"""
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload['email']
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def send_verification_email(user):
    """Send email verification link"""
    try:
        token = generate_email_token(user.email)
        verification_url = url_for('auth.verify_email', token=token, _external=True)
        
        msg = Message(
            subject='Verify Your Email - GreenSrot Organics',
            recipients=[user.email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.body = f'''Welcome to GreenSrot Organics!

Please verify your email address by clicking the link below:

{verification_url}

This link will expire in 24 hours.

If you didn't create an account, please ignore this email.

Best regards,
GreenSrot Organics Team'''
        
        msg.html = f'''<h2>Welcome to GreenSrot Organics!</h2>
<p>Please verify your email address by clicking the link below:</p>
<p><a href="{verification_url}">Verify Email Address</a></p>
<p>This link will expire in 24 hours.</p>
<p>If you didn't create an account, please ignore this email.</p>
<hr>
<p>Best regards,<br>GreenSrot Organics Team</p>'''
        
        current_app.mail.send(msg)
        return True
    except Exception as e:
        current_app.logger.error(f'Failed to send verification email: {str(e)}')
        return False

def send_notification_email(user, subject, message):
    """Send notification email"""
    try:
        msg = Message(
            subject=subject,
            recipients=[user.email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.body = message
        current_app.mail.send(msg)
        return True
    except Exception as e:
        current_app.logger.error(f'Failed to send notification email: {str(e)}')
        return False

def generate_order_number():
    """Generate unique order number"""
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = ''.join(secrets.choice(string.digits) for _ in range(4))
    return f'GS{timestamp}{random_part}'

def format_currency(amount):
    """Format amount as Indian currency"""
    return f'₹{amount:,.2f}'

def calculate_discount(price, discount_percentage):
    """Calculate discounted price"""
    discount_amount = price * (discount_percentage / 100)
    return price - discount_amount

def get_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in kilometers"""
    from math import radians, sin, cos, sqrt, atan2
    
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    radius = 6371  # Earth's radius in kilometers
    
    return radius * c

def validate_coordinates(latitude, longitude):
    """Validate geographic coordinates"""
    try:
        lat = float(latitude)
        lon = float(longitude)
        
        if -90 <= lat <= 90 and -180 <= lon <= 180:
            return True, lat, lon
        return False, None, None
    except (ValueError, TypeError):
        return False, None, None

def generate_random_password(length=12):
    """Generate random password"""
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(chars) for _ in range(length))

def get_user_type_abbreviation(user_type):
    """Get abbreviation for user type"""
    abbreviations = {
        'seller': 'SLR',
        'buyer': 'BYR',
        'admin': 'ADM'
    }
    return abbreviations.get(user_type, 'USR')

def sanitize_input(text):
    """Sanitize user input"""
    if not text:
        return ''
    
    # Remove excessive whitespace
    text = ' '.join(text.split())
    
    # Escape HTML characters
    text = text.replace('<', '&lt;').replace('>', '&gt;')
    
    return text.strip()

def paginate_query(query, page, per_page):
    """Paginate SQLAlchemy query"""
    if page < 1:
        page = 1
    
    items = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return {
        'items': items.items,
        'page': items.page,
        'per_page': items.per_page,
        'total': items.total,
        'pages': items.pages
    }

def format_phone_number(phone):
    """Format phone number to E.164 format"""
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    # Add country code if missing (assuming India)
    if digits.startswith('0'):
        digits = digits[1:]
    
    if not digits.startswith('91') and len(digits) == 10:
        digits = '91' + digits
    
    return '+' + digits