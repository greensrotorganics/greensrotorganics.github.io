from flask import request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from functools import wraps
from app.models import User

def seller_required(fn):
    """Decorator to require seller role"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_uuid = get_jwt_identity()
            
            user = User.query.filter_by(uuid=user_uuid).first()
            if not user or user.user_type != 'seller':
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'SELLER_REQUIRED',
                        'message': 'Seller access required'
                    }
                }), 403
            
            # Add user to request context
            request.current_user = user
            return fn(*args, **kwargs)
            
        except Exception as e:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTHENTICATION_FAILED',
                    'message': 'Authentication failed'
                }
            }), 401
    
    return wrapper


def buyer_required(fn):
    """Decorator to require buyer role"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_uuid = get_jwt_identity()
            
            user = User.query.filter_by(uuid=user_uuid).first()
            if not user or user.user_type != 'buyer':
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'BUYER_REQUIRED',
                        'message': 'Buyer access required'
                    }
                }), 403
            
            request.current_user = user
            return fn(*args, **kwargs)
            
        except Exception as e:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTHENTICATION_FAILED',
                    'message': 'Authentication failed'
                }
            }), 401
    
    return wrapper


def admin_required(fn):
    """Decorator to require admin role"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            user_uuid = get_jwt_identity()
            
            user = User.query.filter_by(uuid=user_uuid).first()
            if not user or user.user_type != 'admin':
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'ADMIN_REQUIRED',
                        'message': 'Admin access required'
                    }
                }), 403
            
            request.current_user = user
            return fn(*args, **kwargs)
            
        except Exception as e:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTHENTICATION_FAILED',
                    'message': 'Authentication failed'
                }
            }), 401
    
    return wrapper


def jwt_optional(fn):
    """Decorator for optional JWT authentication"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request(optional=True)
            user_uuid = get_jwt_identity()
            
            if user_uuid:
                user = User.query.filter_by(uuid=user_uuid).first()
                if user:
                    request.current_user = user
                else:
                    request.current_user = None
            else:
                request.current_user = None
                
        except:
            request.current_user = None
        
        return fn(*args, **kwargs)
    
    return wrapper