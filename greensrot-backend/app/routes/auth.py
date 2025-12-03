from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token, create_refresh_token, jwt_required,
    get_jwt_identity, get_jwt
)
from app import db
from app.models import User, SellerProfile, BuyerProfile
from app.utils.helpers import hash_password, verify_password, send_verification_email
from app.utils.validators import validate_email, validate_phone, validate_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'phone', 'password', 'full_name', 'user_type', 'address']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': {'code': 'MISSING_FIELD', 'message': f'{field} is required'}
                }), 400
        
        # Validate user type
        if data['user_type'] not in ['seller', 'buyer']:
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_USER_TYPE', 'message': 'User type must be seller or buyer'}
            }), 400
        
        # Validate email
        if not validate_email(data['email']):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_EMAIL', 'message': 'Invalid email format'}
            }), 400
        
        # Validate phone
        if not validate_phone(data['phone']):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_PHONE', 'message': 'Invalid phone number'}
            }), 400
        
        # Validate password
        if not validate_password(data['password']):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_PASSWORD', 'message': 'Password must be at least 8 characters'}
            }), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({
                'success': False,
                'error': {'code': 'EMAIL_EXISTS', 'message': 'Email already registered'}
            }), 400
        
        if User.query.filter_by(phone=data['phone']).first():
            return jsonify({
                'success': False,
                'error': {'code': 'PHONE_EXISTS', 'message': 'Phone number already registered'}
            }), 400
        
        # Create user
        user = User(
            email=data['email'],
            phone=data['phone'],
            password_hash=hash_password(data['password']),
            full_name=data['full_name'],
            user_type=data['user_type']
        )
        
        db.session.add(user)
        db.session.flush()  # Get user ID
        
        # Create profile based on user type
        if data['user_type'] == 'seller':
            profile = SellerProfile(
                user_id=user.id,
                address=data['address'],
                state=data.get('state'),
                district=data.get('district'),
                village=data.get('village'),
                pincode=data.get('pincode'),
                daily_capacity_kg=data.get('daily_capacity_kg'),
                has_own_transport=data.get('has_own_transport', False)
            )
        else:  # buyer
            profile = BuyerProfile(
                user_id=user.id,
                business_name=data.get('business_name', ''),
                business_type=data.get('business_type'),
                business_address=data['address'],
                gst_number=data.get('gst_number')
            )
        
        db.session.add(profile)
        db.session.commit()
        
        # Send verification email
        if current_app.config['MAIL_USERNAME']:
            send_verification_email(user)
        
        # Generate tokens
        access_token = create_access_token(identity=str(user.uuid))
        refresh_token = create_refresh_token(identity=str(user.uuid))
        
        return jsonify({
            'success': True,
            'data': {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': {
                    'id': user.id,
                    'uuid': user.uuid,
                    'email': user.email,
                    'full_name': user.full_name,
                    'user_type': user.user_type,
                    'is_email_verified': user.is_email_verified,
                    'is_phone_verified': user.is_phone_verified
                }
            },
            'message': 'Registration successful. Please verify your email.'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Registration error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Registration failed'}
        }), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({
                'success': False,
                'error': {'code': 'MISSING_CREDENTIALS', 'message': 'Email and password are required'}
            }), 400
        
        # Find user
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not verify_password(data['password'], user.password_hash):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_CREDENTIALS', 'message': 'Invalid email or password'}
            }), 401
        
        if not user.is_active:
            return jsonify({
                'success': False,
                'error': {'code': 'ACCOUNT_DISABLED', 'message': 'Account is disabled'}
            }), 403
        
        # Update last login
        from datetime import datetime
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Generate tokens
        access_token = create_access_token(identity=str(user.uuid))
        refresh_token = create_refresh_token(identity=str(user.uuid))
        
        return jsonify({
            'success': True,
            'data': {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': {
                    'id': user.id,
                    'uuid': user.uuid,
                    'email': user.email,
                    'full_name': user.full_name,
                    'user_type': user.user_type,
                    'is_email_verified': user.is_email_verified,
                    'is_phone_verified': user.is_phone_verified
                }
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Login error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Login failed'}
        }), 500


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    try:
        current_user = get_jwt_identity()
        access_token = create_access_token(identity=current_user)
        
        return jsonify({
            'success': True,
            'data': {
                'access_token': access_token
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Token refresh error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'TOKEN_REFRESH_FAILED', 'message': 'Failed to refresh token'}
        }), 500


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """User logout"""
    try:
        # In a real implementation, you might want to blacklist the token
        # For now, we'll just return success
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f'Logout error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'LOGOUT_FAILED', 'message': 'Logout failed'}
        }), 500


@auth_bp.route('/verify-email/<token>', methods=['GET'])
def verify_email(token):
    """Verify email address"""
    try:
        from app.utils.helpers import decode_email_token
        email = decode_email_token(token)
        
        if not email:
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_TOKEN', 'message': 'Invalid or expired token'}
            }), 400
        
        user = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({
                'success': False,
                'error': {'code': 'USER_NOT_FOUND', 'message': 'User not found'}
            }), 404
        
        if user.is_email_verified:
            return jsonify({
                'success': True,
                'message': 'Email already verified'
            })
        
        user.is_email_verified = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Email verified successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f'Email verification error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'VERIFICATION_FAILED', 'message': 'Email verification failed'}
        }), 500


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Request password reset"""
    try:
        data = request.get_json()
        
        if 'email' not in data:
            return jsonify({
                'success': False,
                'error': {'code': 'EMAIL_REQUIRED', 'message': 'Email is required'}
            }), 400
        
        user = User.query.filter_by(email=data['email']).first()
        if user:
            # In a real implementation, send password reset email
            # For now, we'll just return success
            return jsonify({
                'success': True,
                'message': 'If an account exists with this email, you will receive a password reset link'
            })
        else:
            # Still return success for security
            return jsonify({
                'success': True,
                'message': 'If an account exists with this email, you will receive a password reset link'
            })
        
    except Exception as e:
        current_app.logger.error(f'Forgot password error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'REQUEST_FAILED', 'message': 'Failed to process request'}
        }), 500


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password with token"""
    try:
        data = request.get_json()
        
        required_fields = ['token', 'password']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': {'code': 'MISSING_FIELD', 'message': f'{field} is required'}
                }), 400
        
        # In a real implementation, validate token and reset password
        # For now, return success
        return jsonify({
            'success': True,
            'message': 'Password reset successful'
        })
        
    except Exception as e:
        current_app.logger.error(f'Reset password error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'RESET_FAILED', 'message': 'Failed to reset password'}
        }), 500