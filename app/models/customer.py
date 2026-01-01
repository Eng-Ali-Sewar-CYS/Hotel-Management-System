"""
Customer Model - نموذج العميل/النزيل
يمثل عملاء الفندق والنزلاء
"""
from app import db
from datetime import datetime


class Customer(db.Model):
    """نموذج العميل - نزلاء الفندق"""
    
    __tablename__ = 'customers'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    
    # Personal Information
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False, index=True)
    email = db.Column(db.String(120))
    id_card_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    nationality = db.Column(db.String(50))
    date_of_birth = db.Column(db.Date)
    
    # Address Information
    address = db.Column(db.Text)
    city = db.Column(db.String(50))
    country = db.Column(db.String(50))
    
    # Customer Type
    customer_type = db.Column(db.String(20), default='regular')
    # Types: regular, vip, corporate, government
    
    # Notes and Preferences
    notes = db.Column(db.Text)
    special_requirements = db.Column(db.Text)
    
    # Status
    is_blacklisted = db.Column(db.Boolean, default=False)
    blacklist_reason = db.Column(db.Text)
    
    # Statistics
    total_bookings = db.Column(db.Integer, default=0)
    total_spent = db.Column(db.Float, default=0.0)
    loyalty_points = db.Column(db.Integer, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_visit = db.Column(db.DateTime)
    
    # Relationships
    bookings = db.relationship('Booking', backref='customer', lazy='dynamic',
                              cascade='all, delete-orphan')
    
    def get_active_bookings(self):
        """الحصول على الحجوزات النشطة"""
        from app.models.booking import Booking
        return self.bookings.filter(
            Booking.status.in_(['confirmed', 'checked_in'])
        ).all()
    
    def get_booking_history(self):
        """الحصول على سجل الحجوزات"""
        return self.bookings.order_by(db.desc('created_at')).all()
    
    def update_statistics(self):
        """تحديث الإحصائيات"""
        from app.models.booking import Booking
        completed_bookings = self.bookings.filter_by(status='completed').all()
        self.total_bookings = len(completed_bookings)
        self.total_spent = sum(booking.total_price for booking in completed_bookings)
        self.loyalty_points = int(self.total_spent / 10)  # نقطة لكل 10 ريال
    
    def get_customer_type_display(self):
        """عرض نوع العميل بالعربية"""
        types = {
            'regular': 'عادي',
            'vip': 'VIP',
            'corporate': 'شركات',
            'government': 'حكومي'
        }
        return types.get(self.customer_type, 'عادي')
    
    def __repr__(self):
        return f'<Customer {self.full_name}>'

