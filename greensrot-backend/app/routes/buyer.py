from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from app import db
from app.models import User, BuyerProfile, BuyerOrder, Package, Payment, Delivery
from app.middleware.auth_middleware import buyer_required
from app.utils.helpers import paginate_query
from app.utils.payments import payment_service
from app.services.buyer_service import BuyerService
from datetime import datetime

buyer_bp = Blueprint('buyer', __name__)


@buyer_bp.route('/profile', methods=['GET'])
@jwt_required()
@buyer_required
def get_profile():
    """Get buyer profile"""
    try:
        user = request.current_user
        
        profile = BuyerProfile.query.filter_by(user_id=user.id).first()
        
        if not profile:
            return jsonify({
                'success': False,
                'error': {'code': 'PROFILE_NOT_FOUND', 'message': 'Buyer profile not found'}
            }), 404
        
        profile_data = {
            'id': profile.id,
            'business_name': profile.business_name,
            'business_type': profile.business_type,
            'business_address': profile.business_address,
            'gst_number': profile.gst_number,
            'avg_monthly_requirement_kg': float(profile.avg_monthly_requirement_kg) if profile.avg_monthly_requirement_kg else None,
            'credit_limit': float(profile.credit_limit) if profile.credit_limit else 0,
            'current_outstanding': float(profile.current_outstanding) if profile.current_outstanding else 0,
            'payment_terms': profile.payment_terms,
            'rating': float(profile.rating) if profile.rating else 0,
            'total_purchases': float(profile.total_purchases) if profile.total_purchases else 0,
            'total_spent': float(profile.total_spent) if profile.total_spent else 0,
            'preferred_delivery_timings': profile.preferred_delivery_timings
        }
        
        user_data = {
            'id': user.id,
            'uuid': user.uuid,
            'email': user.email,
            'phone': user.phone,
            'full_name': user.full_name,
            'profile_image_url': user.profile_image_url,
            'is_email_verified': user.is_email_verified,
            'is_phone_verified': user.is_phone_verified,
            'last_login': user.last_login.isoformat() if user.last_login else None
        }
        
        return jsonify({
            'success': True,
            'data': {
                'user': user_data,
                'profile': profile_data
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get buyer profile error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch profile'}
        }), 500


@buyer_bp.route('/profile', methods=['PUT'])
@jwt_required()
@buyer_required
def update_profile():
    """Update buyer profile"""
    try:
        data = request.get_json()
        user = request.current_user
        
        profile = BuyerProfile.query.filter_by(user_id=user.id).first()
        
        if not profile:
            return jsonify({
                'success': False,
                'error': {'code': 'PROFILE_NOT_FOUND', 'message': 'Buyer profile not found'}
            }), 404
        
        # Update profile fields
        updatable_fields = [
            'business_name', 'business_type', 'business_address',
            'gst_number', 'avg_monthly_requirement_kg', 'payment_terms',
            'preferred_delivery_timings'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(profile, field, data[field])
        
        # Update user fields if provided
        if 'full_name' in data:
            user.full_name = data['full_name']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Update buyer profile error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to update profile'}
        }), 500


@buyer_bp.route('/stats', methods=['GET'])
@jwt_required()
@buyer_required
def get_stats():
    """Get buyer dashboard statistics"""
    try:
        user = request.current_user
        
        stats = BuyerService.get_buyer_stats(user.id)
        
        return jsonify({
            'success': True,
            'data': {
                'stats': stats
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get buyer stats error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch statistics'}
        }), 500


@buyer_bp.route('/packages', methods=['GET'])
@jwt_required()
@buyer_required
def get_packages():
    """Get available packages for buyers"""
    try:
        # Get query parameters
        quality = request.args.get('quality')
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        min_quantity = request.args.get('min_quantity', type=float)
        sort_by = request.args.get('sort_by', 'newest')
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 12, type=int)
        
        # Build query
        query = Package.query.filter_by(is_active=True)
        
        # Apply filters
        if quality:
            query = query.filter_by(quality_type=quality)
        
        if min_price:
            query = query.filter(Package.base_price_per_kg >= min_price)
        
        if max_price:
            query = query.filter(Package.base_price_per_kg <= max_price)
        
        if min_quantity:
            query = query.filter(Package.available_kg >= min_quantity)
        
        # Apply sorting
        if sort_by == 'price_asc':
            query = query.order_by(Package.base_price_per_kg.asc())
        elif sort_by == 'price_desc':
            query = query.order_by(Package.base_price_per_kg.desc())
        elif sort_by == 'discount':
            query = query.order_by(Package.discount_percentage.desc())
        else:  # newest
            query = query.order_by(Package.created_at.desc())
        
        # Paginate results
        paginated = paginate_query(query, page, limit)
        
        # Prepare response data
        packages_data = []
        for package in paginated['items']:
            # Calculate discounted price
            discounted_price = float(package.base_price_per_kg) * (1 - float(package.discount_percentage) / 100)
            
            package_data = {
                'id': package.id,
                'uuid': package.uuid,
                'name': package.name,
                'description': package.description,
                'quantity_kg': float(package.quantity_kg),
                'available_kg': float(package.available_kg),
                'quality_type': package.quality_type,
                'base_price_per_kg': float(package.base_price_per_kg),
                'discounted_price_per_kg': discounted_price,
                'discount_percentage': float(package.discount_percentage),
                'min_order_kg': float(package.min_order_kg),
                'max_order_kg': float(package.max_order_kg) if package.max_order_kg else None,
                'moisture_range': package.moisture_range,
                'nitrogen_content_range': package.nitrogen_content_range,
                'images': package.images or [],
                'tags': package.tags or [],
                'created_at': package.created_at.isoformat()
            }
            
            # Add availability status
            if package.available_kg >= package.min_order_kg:
                package_data['availability'] = 'available'
            elif package.available_kg > 0:
                package_data['availability'] = 'limited'
            else:
                package_data['availability'] = 'out_of_stock'
            
            packages_data.append(package_data)
        
        return jsonify({
            'success': True,
            'data': packages_data,
            'meta': {
                'page': paginated['page'],
                'limit': paginated['per_page'],
                'total': paginated['total'],
                'pages': paginated['pages']
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get buyer packages error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch packages'}
        }), 500


@buyer_bp.route('/orders', methods=['POST'])
@jwt_required()
@buyer_required
def create_order():
    """Create new order"""
    try:
        data = request.get_json()
        user = request.current_user
        
        # Validate required fields
        required_fields = ['package_id', 'quantity_kg', 'delivery_address']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': {'code': 'MISSING_FIELD', 'message': f'{field} is required'}
                }), 400
        
        # Validate quantity
        from app.utils.validators import validate_quantity
        if not validate_quantity(data['quantity_kg']):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_QUANTITY', 'message': 'Invalid quantity'}
            }), 400
        
        # Validate package
        package = Package.query.filter_by(uuid=data['package_id'], is_active=True).first()
        if not package:
            return jsonify({
                'success': False,
                'error': {'code': 'PACKAGE_NOT_FOUND', 'message': 'Package not found'}
            }), 404
        
        # Check availability
        quantity = float(data['quantity_kg'])
        if quantity < float(package.min_order_kg):
            return jsonify({
                'success': False,
                'error': {'code': 'MIN_ORDER', 'message': f'Minimum order quantity is {package.min_order_kg} kg'}
            }), 400
        
        if package.max_order_kg and quantity > float(package.max_order_kg):
            return jsonify({
                'success': False,
                'error': {'code': 'MAX_ORDER', 'message': f'Maximum order quantity is {package.max_order_kg} kg'}
            }), 400
        
        if quantity > float(package.available_kg):
            return jsonify({
                'success': False,
                'error': {'code': 'INSUFFICIENT_STOCK', 'message': f'Only {package.available_kg} kg available'}
            }), 400
        
        # Create order
        order = BuyerService.create_order(user.id, package.id, data)
        
        return jsonify({
            'success': True,
            'data': {
                'id': order.id,
                'uuid': order.uuid,
                'package_name': package.name,
                'quantity_kg': float(order.quantity_kg),
                'unit_price': float(order.unit_price),
                'total_amount': float(order.total_amount),
                'final_amount': float(order.final_amount),
                'status': order.status,
                'payment_status': order.payment_status,
                'delivery_date': order.delivery_date.isoformat() if order.delivery_date else None,
                'created_at': order.created_at.isoformat()
            },
            'message': 'Order created successfully'
        }), 201
        
    except Exception as e:
        current_app.logger.error(f'Create order error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to create order'}
        }), 500


@buyer_bp.route('/orders', methods=['GET'])
@jwt_required()
@buyer_required
def get_orders():
    """Get buyer orders"""
    try:
        user = request.current_user
        
        # Get query parameters
        status = request.args.get('status')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        
        filters = {
            'status': status,
            'start_date': start_date,
            'end_date': end_date
        }
        
        query = BuyerService.get_orders(user.id, filters)
        paginated = paginate_query(query, page, limit)
        
        orders_data = []
        for order in paginated['items']:
            package = order.package
            
            order_data = {
                'id': order.id,
                'uuid': order.uuid,
                'package': {
                    'id': package.id,
                    'name': package.name,
                    'quality_type': package.quality_type
                } if package else None,
                'quantity_kg': float(order.quantity_kg),
                'unit_price': float(order.unit_price),
                'total_amount': float(order.total_amount),
                'final_amount': float(order.final_amount),
                'delivery_date': order.delivery_date.isoformat() if order.delivery_date else None,
                'delivery_address': order.delivery_address,
                'status': order.status,
                'payment_status': order.payment_status,
                'payment_method': order.payment_method,
                'created_at': order.created_at.isoformat(),
                'updated_at': order.updated_at.isoformat()
            }
            
            orders_data.append(order_data)
        
        return jsonify({
            'success': True,
            'data': {
                'orders': orders_data
            },
            'meta': {
                'page': paginated['page'],
                'limit': paginated['per_page'],
                'total': paginated['total'],
                'pages': paginated['pages']
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get orders error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch orders'}
        }), 500


@buyer_bp.route('/orders/<uuid>', methods=['GET'])
@jwt_required()
@buyer_required
def get_order(uuid):
    """Get specific order details"""
    try:
        user = request.current_user
        
        order = BuyerOrder.query.filter_by(uuid=uuid, buyer_id=user.id).first()
        
        if not order:
            return jsonify({
                'success': False,
                'error': {'code': 'NOT_FOUND', 'message': 'Order not found'}
            }), 404
        
        package = order.package
        
        order_data = {
            'id': order.id,
            'uuid': order.uuid,
            'package': {
                'id': package.id,
                'uuid': package.uuid,
                'name': package.name,
                'description': package.description,
                'quality_type': package.quality_type,
                'images': package.images or []
            } if package else None,
            'quantity_kg': float(order.quantity_kg),
            'unit_price': float(order.unit_price),
            'total_amount': float(order.total_amount),
            'discount_amount': float(order.discount_amount),
            'final_amount': float(order.final_amount),
            'delivery_date': order.delivery_date.isoformat() if order.delivery_date else None,
            'delivery_address': order.delivery_address,
            'delivery_instructions': order.delivery_instructions,
            'status': order.status,
            'payment_status': order.payment_status,
            'payment_method': order.payment_method,
            'transaction_id': order.transaction_id,
            'notes': order.notes,
            'created_at': order.created_at.isoformat(),
            'updated_at': order.updated_at.isoformat()
        }
        
        # Get payment information
        payment = Payment.query.filter_by(order_id=order.id, payment_type='buyer_payment').first()
        if payment:
            order_data['payment'] = {
                'id': payment.id,
                'uuid': payment.uuid,
                'amount': float(payment.amount),
                'status': payment.status,
                'payment_date': payment.payment_date.isoformat() if payment.payment_date else None
            }
        
        # Get delivery information
        delivery = Delivery.query.filter_by(order_id=order.id).first()
        if delivery:
            order_data['delivery'] = {
                'id': delivery.id,
                'uuid': delivery.uuid,
                'status': delivery.status,
                'scheduled_date': delivery.scheduled_date.isoformat() if delivery.scheduled_date else None,
                'actual_delivery_date': delivery.actual_delivery_date.isoformat() if delivery.actual_delivery_date else None,
                'vehicle_number': delivery.vehicle_number
            }
        
        return jsonify({
            'success': True,
            'data': order_data
        })
        
    except Exception as e:
        current_app.logger.error(f'Get order error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch order'}
        }), 500


@buyer_bp.route('/orders/<uuid>/track', methods=['GET'])
@jwt_required()
@buyer_required
def track_order(uuid):
    """Track order delivery"""
    try:
        user = request.current_user
        
        order = BuyerOrder.query.filter_by(uuid=uuid, buyer_id=user.id).first()
        
        if not order:
            return jsonify({
                'success': False,
                'error': {'code': 'NOT_FOUND', 'message': 'Order not found'}
            }), 404
        
        delivery = Delivery.query.filter_by(order_id=order.id).first()
        
        if not delivery:
            return jsonify({
                'success': False,
                'error': {'code': 'DELIVERY_NOT_FOUND', 'message': 'Delivery not scheduled yet'}
            }), 404
        
        # Get delivery timeline
        timeline = BuyerService.get_delivery_timeline(order.id)
        
        tracking_data = {
            'order_id': order.id,
            'order_status': order.status,
            'delivery': {
                'id': delivery.id,
                'status': delivery.status,
                'scheduled_date': delivery.scheduled_date.isoformat() if delivery.scheduled_date else None,
                'actual_delivery_date': delivery.actual_delivery_date.isoformat() if delivery.actual_delivery_date else None,
                'vehicle_number': delivery.vehicle_number,
                'driver_notes': delivery.driver_notes
            },
            'timeline': timeline
        }
        
        return jsonify({
            'success': True,
            'data': tracking_data
        })
        
    except Exception as e:
        current_app.logger.error(f'Track order error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to track order'}
        }), 500


@buyer_bp.route('/orders/<uuid>/cancel', methods=['POST'])
@jwt_required()
@buyer_required
def cancel_order(uuid):
    """Cancel order"""
    try:
        user = request.current_user
        
        order = BuyerOrder.query.filter_by(uuid=uuid, buyer_id=user.id).first()
        
        if not order:
            return jsonify({
                'success': False,
                'error': {'code': 'NOT_FOUND', 'message': 'Order not found'}
            }), 404
        
        # Check if order can be cancelled
        cancellable_statuses = ['pending', 'confirmed']
        if order.status not in cancellable_statuses:
            return jsonify({
                'success': False,
                'error': {'code': 'CANCELLATION_NOT_ALLOWED', 'message': f'Cannot cancel order with status: {order.status}'}
            }), 400
        
        order.status = 'cancelled'
        order.updated_at = datetime.utcnow()
        
        # Refund payment if paid
        if order.payment_status == 'paid':
            payment = Payment.query.filter_by(order_id=order.id, payment_type='buyer_payment').first()
            if payment:
                # Initiate refund
                payment_service.refund_payment(payment.id)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Order cancelled successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Cancel order error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to cancel order'}
        }), 500


@buyer_bp.route('/orders/<uuid>/payment', methods=['POST'])
@jwt_required()
@buyer_required
def create_payment(uuid):
    """Create payment for order"""
    try:
        data = request.get_json()
        user = request.current_user
        
        order = BuyerOrder.query.filter_by(uuid=uuid, buyer_id=user.id).first()
        
        if not order:
            return jsonify({
                'success': False,
                'error': {'code': 'NOT_FOUND', 'message': 'Order not found'}
            }), 404
        
        if order.payment_status == 'paid':
            return jsonify({
                'success': False,
                'error': {'code': 'ALREADY_PAID', 'message': 'Order is already paid'}
            }), 400
        
        payment_method = data.get('payment_method', 'razorpay')
        
        # Create payment
        payment_data, error = payment_service.create_buyer_payment(
            order.id,
            float(order.final_amount),
            payment_method
        )
        
        if error:
            return jsonify({
                'success': False,
                'error': {'code': 'PAYMENT_CREATION_FAILED', 'message': error}
            }), 500
        
        return jsonify({
            'success': True,
            'data': payment_data,
            'message': 'Payment initiated successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f'Create payment error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to create payment'}
        }), 500


@buyer_bp.route('/payment-callback', methods=['POST'])
def payment_callback():
    """Handle payment callback from payment gateway"""
    try:
        data = request.get_json()
        
        # Verify payment
        if 'razorpay_order_id' not in data or 'razorpay_payment_id' not in data or 'razorpay_signature' not in data:
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_CALLBACK', 'message': 'Invalid callback data'}
            }), 400
        
        # Find payment by razorpay_order_id
        payment = Payment.query.filter_by(razorpay_order_id=data['razorpay_order_id']).first()
        
        if not payment:
            return jsonify({
                'success': False,
                'error': {'code': 'PAYMENT_NOT_FOUND', 'message': 'Payment not found'}
            }), 404
        
        # Process payment
        success, error = payment_service.process_buyer_payment(payment.id, data)
        
        if not success:
            return jsonify({
                'success': False,
                'error': {'code': 'PAYMENT_FAILED', 'message': error}
            }), 400
        
        return jsonify({
            'success': True,
            'message': 'Payment processed successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f'Payment callback error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Payment processing failed'}
        }), 500