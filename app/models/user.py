"""
User Model - نموذج المستخدم
يمثل مستخدمي النظام (Admin, Receptionist, Accountant, Staff)
"""
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(UserMixin, db.Model):
    """نموذج المستخدم - للموظفين والإدارة"""
    
    __tablename__ = 'users'
    
    # Primary Fields
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Profile Information
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    
    # Role and Permissions
    role = db.Column(db.String(20), nullable=False, default='staff')
    # Roles: admin, receptionist, accountant, staff
    
    # Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    
    # Security
    last_login = db.Column(db.DateTime)
    last_login_ip = db.Column(db.String(45))  # IPv6 support
    failed_login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime)
    
    # Two-Factor Authentication (for future)
    two_factor_enabled = db.Column(db.Boolean, default=False)
    two_factor_secret = db.Column(db.String(32))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Relationships
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic',
                                 foreign_keys='AuditLog.user_id')
    
    def set_password(self, password):
        """تعيين كلمة المرور مع التشفير"""
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        """التحقق من كلمة المرور"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """التحقق من صلاحيات المدير"""
        return self.role == 'admin'
    
    def is_receptionist(self):
        """التحقق من صلاحيات موظف الاستقبال"""
        return self.role == 'receptionist'
    
    def is_accountant(self):
        """التحقق من صلاحيات المحاسب"""
        return self.role == 'accountant'
    
    def can_manage_users(self):
        """هل يمكنه إدارة المستخدمين"""
        return self.role == 'admin'
    
    def can_manage_bookings(self):
        """هل يمكنه إدارة الحجوزات"""
        return self.role in ['admin', 'receptionist']
    
    def can_manage_payments(self):
        """هل يمكنه إدارة المدفوعات"""
        return self.role in ['admin', 'accountant', 'receptionist']
    
    def can_view_reports(self):
        """هل يمكنه عرض التقارير"""
        return self.role in ['admin', 'accountant']

    def has_permission(self, permission):
        """التحقق من الصلاحيات العامة"""
        permissions_map = {
            # Smart Entry permissions
            'view_smart_entry': self.role in ['admin', 'receptionist', 'staff'],
            'manage_smart_entry': self.role in ['admin', 'receptionist'],

            # Surveillance permissions
            'view_surveillance': self.role in ['admin', 'staff'],
            'manage_cameras': self.role in ['admin'],

            # System settings permissions
            'view_system_settings': self.role == 'admin',
            'manage_system_settings': self.role == 'admin',
        }
        return permissions_map.get(permission, False)

    def get_role_display(self):
        """عرض الدور بالعربية"""
        roles = {
            'admin': 'مدير النظام',
            'receptionist': 'موظف استقبال',
            'accountant': 'محاسب',
            'staff': 'موظف'
        }
        return roles.get(self.role, 'غير محدد')
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

