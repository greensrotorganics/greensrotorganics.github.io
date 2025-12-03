from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import logging
from logging.handlers import RotatingFileHandler
import os

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
mail = Mail()
limiter = Limiter(key_func=get_remote_address)

def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    from config import config
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    mail.init_app(app)
    limiter.init_app(app)
    
    # Enable CORS
    CORS(app, origins=app.config['CORS_ORIGINS'], supports_credentials=True)
    
    # Setup logging
    setup_logging(app)
    
    # Import models
    from app import models
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register JWT callbacks
    register_jwt_callbacks()
    
    # Register CLI commands
    register_commands(app)
    
    # Create upload directory
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    
    return app


def setup_logging(app):
    """Configure application logging"""
    if not app.debug:
        # Production logging
        file_handler = RotatingFileHandler(
            app.config['LOG_FILE'],
            maxBytes=1024 * 1024 * 10,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(app.config['LOG_LEVEL'])
        app.logger.addHandler(file_handler)
    
    app.logger.setLevel(app.config['LOG_LEVEL'])


def register_blueprints(app):
    """Register all API blueprints"""
    from app.routes.auth import auth_bp
    from app.routes.seller import seller_bp
    from app.routes.buyer import buyer_bp
    from app.routes.packages import packages_bp
    from app.routes.public import public_bp
    from app.routes.admin import admin_bp
    
    # Public routes
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(public_bp, url_prefix='/api/public')
    
    # Protected routes
    app.register_blueprint(seller_bp, url_prefix='/api/seller')
    app.register_blueprint(buyer_bp, url_prefix='/api/buyer')
    app.register_blueprint(packages_bp, url_prefix='/api/packages')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')


def register_error_handlers(app):
    """Register custom error handlers"""
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': {
                'code': 'NOT_FOUND',
                'message': 'Resource not found'
            }
        }), 404
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'success': False,
            'error': {
                'code': 'BAD_REQUEST',
                'message': str(error)
            }
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'success': False,
            'error': {
                'code': 'UNAUTHORIZED',
                'message': 'Authentication required'
            }
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'success': False,
            'error': {
                'code': 'FORBIDDEN',
                'message': 'Insufficient permissions'
            }
        }), 403
    
    @app.errorhandler(429)
    def ratelimit_handler(error):
        return jsonify({
            'success': False,
            'error': {
                'code': 'RATE_LIMIT_EXCEEDED',
                'message': 'Rate limit exceeded. Please try again later.'
            }
        }), 429
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'Server Error: {error}', exc_info=True)
        return jsonify({
            'success': False,
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An internal server error occurred'
            }
        }), 500


def register_jwt_callbacks():
    """Register JWT callbacks"""
    from flask_jwt_extended import get_jwt
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'success': False,
            'error': {
                'code': 'TOKEN_EXPIRED',
                'message': 'The token has expired'
            }
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'success': False,
            'error': {
                'code': 'INVALID_TOKEN',
                'message': 'Invalid token'
            }
        }), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            'success': False,
            'error': {
                'code': 'MISSING_TOKEN',
                'message': 'Missing authorization token'
            }
        }), 401


def register_commands(app):
    """Register CLI commands"""
    @app.cli.command('init-db')
    def init_db():
        """Initialize the database"""
        db.create_all()
        print('Database initialized')
    
    @app.cli.command('create-admin')
    def create_admin():
        """Create an admin user"""
        from app.models import User
        from app.utils.helpers import hash_password
        
        email = input('Admin email: ')
        password = input('Admin password: ')
        full_name = input('Full name: ')
        phone = input('Phone number: ')
        
        admin = User(
            email=email,
            phone=phone,
            password_hash=hash_password(password),
            full_name=full_name,
            user_type='admin',
            is_email_verified=True,
            is_phone_verified=True
        )
        
        db.session.add(admin)
        db.session.commit()
        print('Admin user created')
    
    @app.cli.command('create-test-data')
    def create_test_data():
        """Create test data"""
        from app.utils.seed import create_test_data as seed_data
        seed_data()
        print('Test data created')