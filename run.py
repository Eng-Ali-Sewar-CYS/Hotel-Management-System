"""
Hotel Management System - Main Entry Point
نقطة دخول النظام الرئيسية
"""
import os
from app import create_app, db
from app.models.user import User
from app.models.customer import Customer
from app.models.room import Room
from app.models.booking import Booking
from app.models.payment import Payment
from app.models.audit_log import AuditLog
from app.models.camera import Camera

# Get environment
env = os.getenv('FLASK_ENV', 'development')
app = create_app(env)


@app.shell_context_processor
def make_shell_context():
    """جعل الكائنات متاحة في shell Flask"""
    return {
        'db': db,
        'User': User,
        'Customer': Customer,
        'Room': Room,
        'Booking': Booking,
        'Payment': Payment,
        'AuditLog': AuditLog,
        'Camera': Camera
    }


@app.cli.command()
def init_db():
    """تهيئة قاعدة البيانات وإنشاء الجداول"""
    db.create_all()
    print("✅ تم إنشاء جداول قاعدة البيانات بنجاح!")


@app.cli.command()
# def create_admin():
#     """إنشاء حساب مدير النظام"""
#     from werkzeug.security import generate_password_hash
#
#     admin = User.query.filter_by(role='admin').first()
#     if admin:
#         print("⚠️  يوجد حساب مدير بالفعل!")
#         return
#
#     admin = User(
#         username='admin',
#         email='admin@hotel.com',
#         full_name='مدير النظام',
#         role='admin',
#         is_active=True
#     )
#     admin.set_password('admin123')  # تغيير كلمة المرور في الإنتاج
#
#     db.session.add(admin)
#     db.session.commit()
#
#     print("✅ تم إنشاء حساب المدير بنجاح!")
#     print("📧 البريد الإلكتروني: admin@hotel.com")
#     print("🔑 كلمة المرور: admin123")
#     print("⚠️  الرجاء تغيير كلمة المرور بعد تسجيل الدخول!")


@app.cli.command()
def seed_data():
    """إدخال بيانات تجريبية للنظام"""
    print("🌱 جاري إدخال البيانات التجريبية...")
    
    # إنشاء مستخدمين
    if not User.query.filter_by(username='receptionist').first():
        receptionist = User(
            username='receptionist',
            email='receptionist@hotel.com',
            full_name='موظف الاستقبال',
            role='receptionist',
            is_active=True
        )
        receptionist.set_password('receptionist123')
        db.session.add(receptionist)
    
    if not User.query.filter_by(username='accountant').first():
        accountant = User(
            username='accountant',
            email='accountant@hotel.com',
            full_name='المحاسب',
            role='accountant',
            is_active=True
        )
        accountant.set_password('accountant123')
        db.session.add(accountant)
    
    # إنشاء غرف نموذجية
    room_types = [
        {'number': '101', 'type': 'Single', 'price': 200.00},
        {'number': '102', 'type': 'Single', 'price': 200.00},
        {'number': '201', 'type': 'Double', 'price': 350.00},
        {'number': '202', 'type': 'Double', 'price': 350.00},
        {'number': '301', 'type': 'Suite', 'price': 600.00},
        {'number': '302', 'type': 'Deluxe', 'price': 800.00},
    ]
    
    for room_data in room_types:
        if not Room.query.filter_by(room_number=room_data['number']).first():
            room = Room(
                room_number=room_data['number'],
                room_type=room_data['type'],
                price_per_night=room_data['price'],
                status='available',
                description=f'غرفة {room_data["type"]} فاخرة'
            )
            db.session.add(room)
    
    db.session.commit()
    print("✅ تم إدخال البيانات التجريبية بنجاح!")


if __name__ == '__main__':
    # Port 5555 for Playit.gg tunnel compatibility
    app.run(host='0.0.0.0', port=5555, debug=True)

