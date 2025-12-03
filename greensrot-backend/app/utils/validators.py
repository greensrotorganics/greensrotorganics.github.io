import re
from datetime import datetime
import phonenumbers

def validate_email(email):
    """Validate email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate phone number"""
    try:
        # Try parsing with phonenumbers library
        parsed = phonenumbers.parse(phone, None)
        return phonenumbers.is_valid_number(parsed)
    except:
        # Fallback to regex for Indian numbers
        pattern = r'^(\+91[\-\s]?)?[0]?(91)?[789]\d{9}$'
        return re.match(pattern, phone) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False
    
    # Check for at least one uppercase, one lowercase, and one digit
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'\d', password):
        return False
    
    return True

def validate_date(date_string, date_format='%Y-%m-%d'):
    """Validate date string"""
    try:
        datetime.strptime(date_string, date_format)
        return True
    except ValueError:
        return False

def validate_pincode(pincode):
    """Validate Indian pincode"""
    pattern = r'^[1-9][0-9]{5}$'
    return re.match(pattern, pincode) is not None

def validate_gst(gst_number):
    """Validate GST number"""
    pattern = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'
    return re.match(pattern, gst_number, re.IGNORECASE) is not None

def validate_pan(pan_number):
    """Validate PAN number"""
    pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$'
    return re.match(pattern, pan_number, re.IGNORECASE) is not None

def validate_aadhar(aadhar_number):
    """Validate Aadhar number"""
    pattern = r'^[2-9]{1}[0-9]{3}\s[0-9]{4}\s[0-9]{4}$'
    return re.match(pattern, aadhar_number) is not None

def validate_ifsc(ifsc_code):
    """Validate IFSC code"""
    pattern = r'^[A-Z]{4}0[A-Z0-9]{6}$'
    return re.match(pattern, ifsc_code, re.IGNORECASE) is not None

def validate_quantity(quantity):
    """Validate quantity (must be positive number)"""
    try:
        qty = float(quantity)
        return qty > 0
    except (ValueError, TypeError):
        return False

def validate_price(price):
    """Validate price (must be non-negative number)"""
    try:
        p = float(price)
        return p >= 0
    except (ValueError, TypeError):
        return False

def validate_percentage(percentage):
    """Validate percentage (0-100)"""
    try:
        p = float(percentage)
        return 0 <= p <= 100
    except (ValueError, TypeError):
        return False

def validate_coordinates(lat, lng):
    """Validate latitude and longitude"""
    try:
        lat = float(lat)
        lng = float(lng)
        return -90 <= lat <= 90 and -180 <= lng <= 180
    except (ValueError, TypeError):
        return False

def validate_json_array(value):
    """Validate if value can be parsed as JSON array"""
    if not value:
        return False
    try:
        import json
        parsed = json.loads(value)
        return isinstance(parsed, list)
    except (json.JSONDecodeError, TypeError):
        return False