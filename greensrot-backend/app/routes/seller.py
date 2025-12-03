from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from app import db
from app.models import User, SellerProfile, SellerSubmission, Payment
from app.middleware.auth_middleware import seller_required
from app.utils.helpers import paginate_query
from app.services.seller_service import SellerService
from datetime import datetime

seller_bp = Blueprint('seller', __name__)


@seller_bp.route('/profile', methods=['GET'])
@jwt_required()
@seller_required
def get_profile():
    """Get seller profile"""
    try:
        user = request.current_user
        
        profile = SellerProfile.query.filter_by(user_id=user.id).first()
        
        if not profile:
            return jsonify({
                'success': False,
                'error': {'code': 'PROFILE_NOT_FOUND', 'message': 'Seller profile not found'}
            }), 404
        
        profile_data = {
            'id': profile.id,
            'business_name': profile.business_name,
            'address': profile.address,
            'state': profile.state,
            'district': profile.district,
            'village': profile.village,
            'pincode': profile.pincode,
            'latitude': float(profile.latitude) if profile.latitude else None,
            'longitude': float(profile.longitude) if profile.longitude else None,
            'daily_capacity_kg': float(profile.daily_capacity_kg) if profile.daily_capacity_kg else None,
            'has_own_transport': profile.has_own_transport,
            'vehicle_details': profile.vehicle_details,
            'bank_account_no': profile.bank_account_no,
            'bank_name': profile.bank_name,
            'ifsc_code': profile.ifsc_code,
            'pan_number': profile.pan_number,
            'aadhar_number': profile.aadhar_number,
            'gst_number': profile.gst_number,
            'rating': float(profile.rating) if profile.rating else 0,
            'total_earnings': float(profile.total_earnings) if profile.total_earnings else 0,
            'total_sold_kg': float(profile.total_sold_kg) if profile.total_sold_kg else 0,
            'document_urls': profile.document_urls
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
        current_app.logger.error(f'Get seller profile error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch profile'}
        }), 500


@seller_bp.route('/profile', methods=['PUT'])
@jwt_required()
@seller_required
def update_profile():
    """Update seller profile"""
    try:
        data = request.get_json()
        user = request.current_user
        
        profile = SellerProfile.query.filter_by(user_id=user.id).first()
        
        if not profile:
            return jsonify({
                'success': False,
                'error': {'code': 'PROFILE_NOT_FOUND', 'message': 'Seller profile not found'}
            }), 404
        
        # Update profile fields
        updatable_fields = [
            'business_name', 'address', 'state', 'district', 'village',
            'pincode', 'latitude', 'longitude', 'daily_capacity_kg',
            'has_own_transport', 'vehicle_details', 'bank_account_no',
            'bank_name', 'ifsc_code', 'pan_number', 'aadhar_number',
            'gst_number', 'document_urls'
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
        current_app.logger.error(f'Update seller profile error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to update profile'}
        }), 500


@seller_bp.route('/stats', methods=['GET'])
@jwt_required()
@seller_required
def get_stats():
    """Get seller dashboard statistics"""
    try:
        user = request.current_user
        
        stats = SellerService.get_seller_stats(user.id)
        
        return jsonify({
            'success': True,
            'data': {
                'stats': stats
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get seller stats error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch statistics'}
        }), 500


@seller_bp.route('/submissions', methods=['POST'])
@jwt_required()
@seller_required
def create_submission():
    """Create new gobar submission"""
    try:
        data = request.get_json()
        user = request.current_user
        
        # Validate required fields
        required_fields = ['quantity_kg', 'quality_type', 'pickup_date', 'location']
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
        
        # Validate quality type
        valid_quality_types = ['fresh', 'semi_composted', 'composted', 'dry']
        if data['quality_type'] not in valid_quality_types:
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_QUALITY', 'message': f'Quality type must be one of: {", ".join(valid_quality_types)}'}
            }), 400
        
        # Validate date
        from app.utils.validators import validate_date
        if not validate_date(data['pickup_date']):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_DATE', 'message': 'Invalid date format. Use YYYY-MM-DD'}
            }), 400
        
        submission = SellerService.create_submission(user.id, data)
        
        return jsonify({
            'success': True,
            'data': {
                'id': submission.id,
                'uuid': submission.uuid,
                'quantity_kg': float(submission.quantity_kg),
                'quality_type': submission.quality_type,
                'pickup_date': submission.pickup_date.isoformat(),
                'location': submission.location,
                'status': submission.status,
                'created_at': submission.created_at.isoformat()
            },
            'message': 'Gobar submission created successfully'
        }), 201
        
    except Exception as e:
        current_app.logger.error(f'Create submission error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to create submission'}
        }), 500


@seller_bp.route('/submissions', methods=['GET'])
@jwt_required()
@seller_required
def get_submissions():
    """Get seller submissions with filters"""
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
        
        query = SellerService.get_submissions(user.id, filters)
        paginated = paginate_query(query, page, limit)
        
        submissions_data = []
        for submission in paginated['items']:
            submissions_data.append({
                'id': submission.id,
                'uuid': submission.uuid,
                'quantity_kg': float(submission.quantity_kg),
                'quality_type': submission.quality_type,
                'moisture_percentage': float(submission.moisture_percentage) if submission.moisture_percentage else None,
                'nitrogen_content': float(submission.nitrogen_content) if submission.nitrogen_content else None,
                'pickup_date': submission.pickup_date.isoformat(),
                'pickup_time_slot': submission.pickup_time_slot,
                'location': submission.location,
                'expected_price_per_kg': float(submission.expected_price_per_kg) if submission.expected_price_per_kg else None,
                'status': submission.status,
                'actual_collected_kg': float(submission.actual_collected_kg) if submission.actual_collected_kg else None,
                'actual_price_per_kg': float(submission.actual_price_per_kg) if submission.actual_price_per_kg else None,
                'collection_date': submission.collection_date.isoformat() if submission.collection_date else None,
                'quality_rating': submission.quality_rating,
                'created_at': submission.created_at.isoformat(),
                'updated_at': submission.updated_at.isoformat()
            })
        
        return jsonify({
            'success': True,
            'data': {
                'submissions': submissions_data
            },
            'meta': {
                'page': paginated['page'],
                'limit': paginated['per_page'],
                'total': paginated['total'],
                'pages': paginated['pages']
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get submissions error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch submissions'}
        }), 500


@seller_bp.route('/submissions/<int:submission_id>', methods=['GET'])
@jwt_required()
@seller_required
def get_submission(submission_id):
    """Get specific submission details"""
    try:
        user = request.current_user
        
        submission = SellerSubmission.query.filter_by(
            id=submission_id,
            seller_id=user.id
        ).first()
        
        if not submission:
            return jsonify({
                'success': False,
                'error': {'code': 'NOT_FOUND', 'message': 'Submission not found'}
            }), 404
        
        submission_data = {
            'id': submission.id,
            'uuid': submission.uuid,
            'quantity_kg': float(submission.quantity_kg),
            'quality_type': submission.quality_type,
            'moisture_percentage': float(submission.moisture_percentage) if submission.moisture_percentage else None,
            'nitrogen_content': float(submission.nitrogen_content) if submission.nitrogen_content else None,
            'pickup_date': submission.pickup_date.isoformat(),
            'pickup_time_slot': submission.pickup_time_slot,
            'location': submission.location,
            'expected_price_per_kg': float(submission.expected_price_per_kg) if submission.expected_price_per_kg else None,
            'status': submission.status,
            'actual_collected_kg': float(submission.actual_collected_kg) if submission.actual_collected_kg else None,
            'actual_price_per_kg': float(submission.actual_price_per_kg) if submission.actual_price_per_kg else None,
            'collection_date': submission.collection_date.isoformat() if submission.collection_date else None,
            'collection_notes': submission.collection_notes,
            'quality_rating': submission.quality_rating,
            'created_at': submission.created_at.isoformat(),
            'updated_at': submission.updated_at.isoformat()
        }
        
        return jsonify({
            'success': True,
            'data': submission_data
        })
        
    except Exception as e:
        current_app.logger.error(f'Get submission error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch submission'}
        }), 500


@seller_bp.route('/submissions/<int:submission_id>/cancel', methods=['PUT'])
@jwt_required()
@seller_required
def cancel_submission(submission_id):
    """Cancel a submission"""
    try:
        user = request.current_user
        
        submission, error = SellerService.cancel_submission(submission_id, user.id)
        
        if error:
            return jsonify({
                'success': False,
                'error': {'code': 'CANCEL_FAILED', 'message': error}
            }), 400
        
        return jsonify({
            'success': True,
            'data': {
                'id': submission.id,
                'status': submission.status
            },
            'message': 'Submission cancelled successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f'Cancel submission error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to cancel submission'}
        }), 500


@seller_bp.route('/payments', methods=['GET'])
@jwt_required()
@seller_required
def get_payments():
    """Get payment history"""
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
        
        query = SellerService.get_payment_history(user.id, filters)
        paginated = paginate_query(query, page, limit)
        
        payments_data = []
        for payment in paginated['items']:
            payments_data.append({
                'id': payment.id,
                'uuid': payment.uuid,
                'amount': float(payment.amount),
                'payment_type': payment.payment_type,
                'payment_method': payment.payment_method,
                'status': payment.status,
                'transaction_id': payment.transaction_id,
                'payment_date': payment.payment_date.isoformat() if payment.payment_date else None,
                'created_at': payment.created_at.isoformat(),
                'submission_id': payment.submission_id
            })
        
        return jsonify({
            'success': True,
            'data': {
                'payments': payments_data
            },
            'meta': {
                'page': paginated['page'],
                'limit': paginated['per_page'],
                'total': paginated['total'],
                'pages': paginated['pages']
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get payments error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch payments'}
        }), 500


@seller_bp.route('/schedule', methods=['GET'])
@jwt_required()
@seller_required
def get_schedule():
    """Get pickup schedule"""
    try:
        user = request.current_user
        
        upcoming_only = request.args.get('upcoming', 'true').lower() == 'true'
        
        schedule = SellerService.get_schedule(user.id, upcoming_only)
        
        schedule_data = []
        for submission in schedule:
            schedule_data.append({
                'id': submission.id,
                'uuid': submission.uuid,
                'quantity_kg': float(submission.quantity_kg),
                'quality_type': submission.quality_type,
                'pickup_date': submission.pickup_date.isoformat(),
                'pickup_time_slot': submission.pickup_time_slot,
                'location': submission.location,
                'status': submission.status,
                'actual_collected_kg': float(submission.actual_collected_kg) if submission.actual_collected_kg else None,
                'actual_price_per_kg': float(submission.actual_price_per_kg) if submission.actual_price_per_kg else None,
                'collection_date': submission.collection_date.isoformat() if submission.collection_date else None
            })
        
        return jsonify({
            'success': True,
            'data': {
                'schedule': schedule_data
            }
        })
        
    except Exception as e:
        current_app.logger.error(f'Get schedule error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to fetch schedule'}
        }), 500


@seller_bp.route('/documents/upload', methods=['POST'])
@jwt_required()
@seller_required
def upload_document():
    """Upload seller document"""
    try:
        user = request.current_user
        
        if 'document' not in request.files:
            return jsonify({
                'success': False,
                'error': {'code': 'NO_FILE', 'message': 'No file provided'}
            }), 400
        
        file = request.files['document']
        doc_type = request.form.get('doc_type')
        
        if not doc_type:
            return jsonify({
                'success': False,
                'error': {'code': 'DOC_TYPE_REQUIRED', 'message': 'Document type is required'}
            }), 400
        
        # Validate file
        from app.utils.file_upload import upload_document, FileUpload
        if not FileUpload.allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': {'code': 'INVALID_FILE_TYPE', 'message': 'Invalid file type'}
            }), 400
        
        # Upload document
        file_url = upload_document(file, user.id, doc_type)
        
        if not file_url:
            return jsonify({
                'success': False,
                'error': {'code': 'UPLOAD_FAILED', 'message': 'Failed to upload document'}
            }), 500
        
        # Update seller profile with document URL
        profile = SellerProfile.query.filter_by(user_id=user.id).first()
        
        if not profile.document_urls:
            profile.document_urls = {}
        
        profile.document_urls[doc_type] = file_url
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'doc_type': doc_type,
                'file_url': file_url
            },
            'message': 'Document uploaded successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Upload document error: {str(e)}')
        return jsonify({
            'success': False,
            'error': {'code': 'SERVER_ERROR', 'message': 'Failed to upload document'}
        }), 500