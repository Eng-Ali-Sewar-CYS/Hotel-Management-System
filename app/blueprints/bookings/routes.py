"""
Bookings Routes - مسارات إدارة الحجوزات
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.blueprints.bookings import bookings_bp
from app.models.booking import Booking
from app.models.customer import Customer
from app.models.room import Room
from app.models.audit_log import AuditLog
from app import db
from datetime import datetime


@bookings_bp.route('/')
@login_required
def list_bookings():
    """عرض قائمة الحجوزات"""
    # الفلترة حسب الحالة
    status_filter = request.args.get('status', '')
    
    query = Booking.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    bookings = query.order_by(Booking.created_at.desc()).limit(100).all()
    
    return render_template('bookings/list.html', bookings=bookings, status_filter=status_filter)


@bookings_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_booking():
    """إضافة حجز جديد"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_bookings():
        return redirect(url_for('auth.unauthorized'))
    
    from app.blueprints.bookings.forms import BookingForm
    
    form = BookingForm()
    
    # تعبئة الخيارات
    form.customer_id.choices = [(c.id, f"{c.full_name} ({c.phone})") for c in Customer.query.order_by(Customer.full_name).all()]
    form.room_id.choices = [(r.id, f"غرفة {r.room_number} - {r.room_type} ({r.price_per_night} ريال)") for r in Room.query.filter_by(status='available').order_by(Room.room_number).all()]
    
    if form.validate_on_submit():
        room = Room.query.get(form.room_id.data)
        
        # التحقق مرة أخرى من توفر الغرفة (Race Condition Safety)
        if not room.is_available():
            flash('عذراً، الغرفة لم تعد متاحة.', 'danger')
            return render_template('bookings/add.html', form=form)

        # إنشاء الحجز
        booking = Booking(
            customer_id=form.customer_id.data,
            room_id=form.room_id.data,
            check_in_date=datetime.combine(form.check_in_date.data, datetime.min.time()),
            check_out_date=datetime.combine(form.check_out_date.data, datetime.min.time()),
            number_of_guests=form.adults.data + form.children.data,
            number_of_adults=form.adults.data,
            number_of_children=form.children.data,
            room_price_per_night=room.price_per_night,
            notes=form.notes.data,
            booking_source='walk_in',
            status='confirmed',
            created_by_id=current_user.id
        )
        
        booking.calculate_booking_details()
        room.status = 'reserved'
        
        db.session.add(booking)
        db.session.commit()
        
        AuditLog.log_booking_create(current_user, booking, request.remote_addr)
        
        flash(f'تم إنشاء الحجز {booking.booking_number} بنجاح', 'success')
        return redirect(url_for('bookings.view_booking', booking_id=booking.id))
    
    return render_template('bookings/add.html', form=form)


@bookings_bp.route('/view/<int:booking_id>')
@login_required
def view_booking(booking_id):
    """عرض تفاصيل حجز"""
    booking = Booking.query.get_or_404(booking_id)
    
    # الحصول على المدفوعات
    payments = booking.payments.all()
    
    return render_template('bookings/view.html', booking=booking, payments=payments)


@bookings_bp.route('/check-in/<int:booking_id>', methods=['POST'])
@login_required
def check_in(booking_id):
    """تسجيل دخول نزيل"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_bookings():
        return redirect(url_for('auth.unauthorized'))
    
    booking = Booking.query.get_or_404(booking_id)
    
    if booking.status != 'confirmed':
        flash('لا يمكن تسجيل دخول لهذا الحجز', 'danger')
        return redirect(url_for('bookings.view_booking', booking_id=booking_id))
    
    # تسجيل الدخول
    booking.check_in(user_id=current_user.id)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='check_in',
        action_type='booking',
        description=f'تسجيل دخول للحجز {booking.booking_number}',
        target_type='Booking',
        target_id=booking.id,
        target_name=booking.booking_number,
        ip_address=request.remote_addr
    )
    
    flash(f'تم تسجيل دخول الحجز {booking.booking_number} بنجاح', 'success')
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))


@bookings_bp.route('/check-out/<int:booking_id>', methods=['POST'])
@login_required
def check_out(booking_id):
    """تسجيل خروج نزيل"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_bookings():
        return redirect(url_for('auth.unauthorized'))
    
    booking = Booking.query.get_or_404(booking_id)
    
    if booking.status != 'checked_in':
        flash('لا يمكن تسجيل خروج لهذا الحجز', 'danger')
        return redirect(url_for('bookings.view_booking', booking_id=booking_id))
    
    # التحقق من سداد المبلغ الكامل
    if booking.amount_due > 0:
        flash('يجب سداد المبلغ المتبقي قبل تسجيل الخروج', 'warning')
        return redirect(url_for('bookings.view_booking', booking_id=booking_id))
    
    # تسجيل الخروج
    booking.check_out(user_id=current_user.id)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='check_out',
        action_type='booking',
        description=f'تسجيل خروج للحجز {booking.booking_number}',
        target_type='Booking',
        target_id=booking.id,
        target_name=booking.booking_number,
        ip_address=request.remote_addr
    )
    
    flash(f'تم تسجيل خروج الحجز {booking.booking_number} بنجاح', 'success')
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))


@bookings_bp.route('/complete/<int:booking_id>', methods=['POST'])
@login_required
def complete_booking(booking_id):
    """إتمام الحجز"""
    booking = Booking.query.get_or_404(booking_id)
    
    if booking.status == 'checked_out':
        booking.complete()
        db.session.commit()
        flash(f'تم إتمام الحجز {booking.booking_number} بنجاح', 'success')
    
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))


@bookings_bp.route('/cancel/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    """إلغاء حجز"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_bookings():
        return redirect(url_for('auth.unauthorized'))
    
    booking = Booking.query.get_or_404(booking_id)
    reason = request.form.get('reason', '').strip()
    
    if booking.status in ['cancelled', 'completed']:
        flash('لا يمكن إلغاء هذا الحجز', 'danger')
        return redirect(url_for('bookings.view_booking', booking_id=booking_id))
    
    # إلغاء الحجز
    booking.cancel(reason=reason)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='cancel',
        action_type='booking',
        description=f'إلغاء الحجز {booking.booking_number}',
        target_type='Booking',
        target_id=booking.id,
        target_name=booking.booking_number,
        ip_address=request.remote_addr
    )
    
    flash(f'تم إلغاء الحجز {booking.booking_number} بنجاح', 'success')
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))


@bookings_bp.route('/api/check-availability', methods=['POST'])
@login_required
def check_availability():
    """API للتحقق من توفر الغرف"""
    data = request.get_json()
    room_id = data.get('room_id')
    check_in = data.get('check_in')
    check_out = data.get('check_out')
    
    if not all([room_id, check_in, check_out]):
        return jsonify({'available': False, 'message': 'بيانات غير كاملة'})
    
    try:
        check_in_date = datetime.fromisoformat(check_in)
        check_out_date = datetime.fromisoformat(check_out)
    except ValueError:
        return jsonify({'available': False, 'message': 'تنسيق تاريخ غير صحيح'})
    
    # التحقق من وجود حجوزات متعارضة
    conflicting_bookings = Booking.query.filter(
        Booking.room_id == room_id,
        Booking.status.in_(['confirmed', 'checked_in']),
        Booking.check_in_date < check_out_date,
        Booking.check_out_date > check_in_date
    ).count()
    
    if conflicting_bookings > 0:
        return jsonify({
            'available': False,
            'message': 'الغرفة محجوزة في هذه الفترة'
        })
    
    return jsonify({
        'available': True,
        'message': 'الغرفة متاحة'
    })

