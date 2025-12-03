from flask import Blueprint, request, jsonify, current_app
from app import db
from app.models import Package
from app.utils.helpers import paginate_query

public_bp = Blueprint('public', __name__)


@public_bp.route('/packages', methods=['GET'])
def get_packages():
    """Get available packages (public access)"""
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
        
        # Prepare response data (limited info for public)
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
        current_app.logger.error(f'Get public packages error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch packages'}
        }), 500


@public_bp.route('/contact', methods=['POST'])
def contact():
    """Contact form submission"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'phone', 'subject', 'message']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': {'code': 'MISSING_FIELD', 'message': f'{field} is required'}
                }), 400
        
        # Validate email
        from app.utils.validators import validate_email
        if not validate_email(data['email']):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_EMAIL', 'message': 'Invalid email format'}
            }), 400
        
        # Validate phone
        from app.utils.validators import validate_phone
        if not validate_phone(data['phone']):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_PHONE', 'message': 'Invalid phone number'}
            }), 400
        
        # In a real implementation, you would:
        # 1. Save to database
        # 2. Send email to admin
        # 3. Send confirmation email to user
        
        current_app.logger.info(f'Contact form submission: {data}')
        
        return jsonify({
            'success': True,
            'message': 'Thank you for contacting us. We will get back to you soon.'
        })
        
    except Exception as e:
        current_app.logger.error(f'Contact form error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to submit contact form'}
        }), 500


@public_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        db.session.execute('SELECT 1')
        
        return jsonify({
            'success': True,
            'data': {
                'status': 'healthy',
                'timestamp': datetime.utcnow().isoformat(),
                'service': 'GreenSrot Organics API'
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Health check error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {
                'code': 'SERVICE_UNAVAILABLE',
                'message': 'Service is experiencing issues'
            }
        }), 503


@public_bp.route('/stats', methods=['GET'])
def get_public_stats():
    """Get public statistics about the platform"""
    try:
        from app.models import User, Package, BuyerOrder
        
        # Get total sellers
        total_sellers = User.query.filter_by(user_type='seller', is_active=True).count()
        
        # Get total buyers
        total_buyers = User.query.filter_by(user_type='buyer', is_active=True).count()
        
        # Get total packages
        total_packages = Package.query.filter_by(is_active=True).count()
        
        # Get total kg traded (approximate)
        total_kg = 0
        # This would be calculated from completed orders in real implementation
        
        stats = {
            'total_sellers': total_sellers,
            'total_buyers': total_buyers,
            'total_packages': total_packages,
            'total_kg_traded': total_kg,
            'serving_states': ['Haryana', 'Punjab', 'Uttar Pradesh', 'Rajasthan'],
            'quality_types': ['fresh', 'semi_composted', 'composted', 'dry']
        }
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        current_app.logger.error(f'Get public stats error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch statistics'}
        }), 500