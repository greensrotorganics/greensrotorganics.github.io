from datetime import datetime
from app import db
import uuid

class BaseModel(db.Model):
    """Base model with common fields"""
    __abstract__ = True
    
    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def save(self):
        """Save the model to database"""
        db.session.add(self)
        db.session.commit()
    
    def delete(self):
        """Delete the model from database"""
        db.session.delete(self)
        db.session.commit()
    
    def update(self, **kwargs):
        """Update model attributes"""
        for key, value in kwargs.items():
            setattr(self, key, value)
        self.updated_at = datetime.utcnow()
        db.session.commit()


class User(BaseModel):
    """User model for all user types"""
    __tablename__ = 'users'
    
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # seller, buyer, admin
    profile_image_url = db.Column(db.String(500))
    is_email_verified = db.Column(db.Boolean, default=False)
    is_phone_verified = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    seller_profile = db.relationship('SellerProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    buyer_profile = db.relationship('BuyerProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    seller_submissions = db.relationship('SellerSubmission', backref='seller', lazy='dynamic')
    buyer_orders = db.relationship('BuyerOrder', backref='buyer', lazy='dynamic')
    payments = db.relationship('Payment', backref='user', lazy='dynamic')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic')
    
    def __repr__(self):
        return f'<User {self.email}>'


class SellerProfile(db.Model):
    """Seller profile extending user"""
    __tablename__ = 'seller_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    business_name = db.Column(db.String(255))
    address = db.Column(db.Text, nullable=False)
    state = db.Column(db.String(100))
    district = db.Column(db.String(100))
    village = db.Column(db.String(100))
    pincode = db.Column(db.String(10))
    latitude = db.Column(db.Numeric(10, 8))
    longitude = db.Column(db.Numeric(11, 8))
    daily_capacity_kg = db.Column(db.Numeric(10, 2))
    has_own_transport = db.Column(db.Boolean, default=False)
    vehicle_details = db.Column(db.JSON)
    bank_account_no = db.Column(db.String(50))
    bank_name = db.Column(db.String(100))
    ifsc_code = db.Column(db.String(20))
    pan_number = db.Column(db.String(20))
    aadhar_number = db.Column(db.String(20))
    gst_number = db.Column(db.String(50))
    rating = db.Column(db.Numeric(3, 2), default=0)
    total_earnings = db.Column(db.Numeric(12, 2), default=0)
    total_sold_kg = db.Column(db.Numeric(12, 2), default=0)
    document_urls = db.Column(db.JSON)
    
    __table_args__ = (
        db.Index('idx_seller_user', 'user_id'),
        db.Index('idx_seller_location', 'state', 'district'),
    )


class BuyerProfile(db.Model):
    """Buyer profile extending user"""
    __tablename__ = 'buyer_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    business_name = db.Column(db.String(255), nullable=False)
    business_type = db.Column(db.String(50))  # biogas_plant, organic_farm, etc.
    business_address = db.Column(db.Text, nullable=False)
    gst_number = db.Column(db.String(50))
    avg_monthly_requirement_kg = db.Column(db.Numeric(12, 2))
    credit_limit = db.Column(db.Numeric(12, 2), default=0)
    current_outstanding = db.Column(db.Numeric(12, 2), default=0)
    payment_terms = db.Column(db.String(100))
    rating = db.Column(db.Numeric(3, 2), default=0)
    total_purchases = db.Column(db.Numeric(12, 2), default=0)
    total_spent = db.Column(db.Numeric(12, 2), default=0)
    preferred_delivery_timings = db.Column(db.String(100))
    
    __table_args__ = (
        db.Index('idx_buyer_user', 'user_id'),
        db.Index('idx_buyer_business_type', 'business_type'),
    )


class SellerSubmission(BaseModel):
    """Gobar offers from sellers"""
    __tablename__ = 'seller_submissions'
    
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    quantity_kg = db.Column(db.Numeric(10, 2), nullable=False)
    quality_type = db.Column(db.String(20), nullable=False)  # fresh, semi_composted, composted, dry
    moisture_percentage = db.Column(db.Numeric(5, 2))
    nitrogen_content = db.Column(db.Numeric(5, 2))
    pickup_date = db.Column(db.Date, nullable=False)
    pickup_time_slot = db.Column(db.String(50))
    location = db.Column(db.String(500), nullable=False)
    expected_price_per_kg = db.Column(db.Numeric(8, 2))
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected, etc.
    actual_collected_kg = db.Column(db.Numeric(10, 2))
    actual_price_per_kg = db.Column(db.Numeric(8, 2))
    collection_date = db.Column(db.DateTime)
    collection_notes = db.Column(db.Text)
    quality_rating = db.Column(db.Integer)  # 1-5
    
    # Relationships
    package_sources = db.relationship('PackageSourcing', backref='submission', lazy='dynamic')
    
    __table_args__ = (
        db.Index('idx_submissions_status', 'status'),
        db.Index('idx_submissions_date', 'pickup_date'),
    )


class Package(BaseModel):
    """Packages created by company"""
    __tablename__ = 'packages'
    
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    quantity_kg = db.Column(db.Numeric(10, 2), nullable=False)
    available_kg = db.Column(db.Numeric(10, 2), nullable=False)
    quality_type = db.Column(db.String(20), nullable=False)  # fresh, semi_composted, etc.
    base_price_per_kg = db.Column(db.Numeric(8, 2), nullable=False)
    discount_percentage = db.Column(db.Numeric(5, 2), default=0)
    min_order_kg = db.Column(db.Numeric(10, 2), default=100)
    max_order_kg = db.Column(db.Numeric(10, 2))
    moisture_range = db.Column(db.String(50))
    nitrogen_content_range = db.Column(db.String(50))
    source_type = db.Column(db.String(20), default='aggregated')  # aggregated, single_source
    location = db.Column(db.String(255))
    is_active = db.Column(db.Boolean, default=True)
    tags = db.Column(db.JSON)
    images = db.Column(db.JSON)  # Array of image URLs
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Relationships
    sourcing = db.relationship('PackageSourcing', backref='package', lazy='dynamic')
    orders = db.relationship('BuyerOrder', backref='package', lazy='dynamic')
    
    __table_args__ = (
        db.Index('idx_packages_quality', 'quality_type'),
        db.Index('idx_packages_active', 'is_active'),
        db.Index('idx_packages_price', 'base_price_per_kg'),
    )


class PackageSourcing(db.Model):
    """Link between packages and seller submissions"""
    __tablename__ = 'package_sourcing'
    
    id = db.Column(db.Integer, primary_key=True)
    package_id = db.Column(db.Integer, db.ForeignKey('packages.id'), nullable=False, index=True)
    seller_submission_id = db.Column(db.Integer, db.ForeignKey('seller_submissions.id'), nullable=False, index=True)
    allocated_kg = db.Column(db.Numeric(10, 2), nullable=False)
    allocated_price = db.Column(db.Numeric(8, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('package_id', 'seller_submission_id'),
    )


class BuyerOrder(BaseModel):
    """Orders placed by buyers"""
    __tablename__ = 'buyer_orders'
    
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    package_id = db.Column(db.Integer, db.ForeignKey('packages.id'), nullable=False)
    quantity_kg = db.Column(db.Numeric(10, 2), nullable=False)
    unit_price = db.Column(db.Numeric(8, 2), nullable=False)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)
    discount_amount = db.Column(db.Numeric(10, 2), default=0)
    final_amount = db.Column(db.Numeric(12, 2), nullable=False)
    delivery_date = db.Column(db.Date)
    delivery_address = db.Column(db.Text, nullable=False)
    delivery_instructions = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, etc.
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, etc.
    payment_method = db.Column(db.String(50))
    transaction_id = db.Column(db.String(255))
    notes = db.Column(db.Text)
    
    # Relationships
    payments = db.relationship('Payment', backref='order', lazy='dynamic')
    deliveries = db.relationship('Delivery', backref='order', lazy='dynamic')
    
    __table_args__ = (
        db.Index('idx_orders_status', 'status'),
        db.Index('idx_orders_payment_status', 'payment_status'),
        db.Index('idx_orders_date', 'created_at'),
    )


class Payment(BaseModel):
    """Payment records"""
    __tablename__ = 'payments'
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    order_id = db.Column(db.Integer, db.ForeignKey('buyer_orders.id'))
    submission_id = db.Column(db.Integer, db.ForeignKey('seller_submissions.id'))
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    payment_type = db.Column(db.String(20), nullable=False)  # seller_payment, buyer_payment, etc.
    payment_method = db.Column(db.String(50), nullable=False)
    transaction_id = db.Column(db.String(255))
    bank_reference = db.Column(db.String(255))
    status = db.Column(db.String(20), default='pending')  # pending, processing, etc.
    razorpay_order_id = db.Column(db.String(255))
    razorpay_payment_id = db.Column(db.String(255))
    razorpay_signature = db.Column(db.String(500))
    payment_date = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    
    __table_args__ = (
        db.Index('idx_payments_status', 'status'),
        db.Index('idx_payments_date', 'payment_date'),
    )


class Delivery(BaseModel):
    """Delivery management"""
    __tablename__ = 'deliveries'
    
    order_id = db.Column(db.Integer, db.ForeignKey('buyer_orders.id'), nullable=False, index=True)
    driver_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    vehicle_number = db.Column(db.String(50))
    pickup_location = db.Column(db.String(500))
    delivery_location = db.Column(db.String(500))
    scheduled_date = db.Column(db.Date)
    actual_delivery_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='scheduled')  # scheduled, dispatched, etc.
    driver_notes = db.Column(db.Text)
    customer_signature = db.Column(db.Text)  # Base64 encoded
    pod_images = db.Column(db.JSON)  # Proof of delivery images
    
    __table_args__ = (
        db.Index('idx_deliveries_status', 'status'),
        db.Index('idx_deliveries_date', 'scheduled_date'),
    )


class Notification(db.Model):
    """User notifications"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    data = db.Column(db.JSON)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_notifications_read', 'is_read'),
    )


class AuditLog(db.Model):
    """Audit trail"""
    __tablename__ = 'audit_log'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(50))
    entity_id = db.Column(db.Integer)
    old_values = db.Column(db.JSON)
    new_values = db.Column(db.JSON)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_audit_user', 'user_id'),
        db.Index('idx_audit_action', 'action'),
        db.Index('idx_audit_date', 'created_at'),
    )