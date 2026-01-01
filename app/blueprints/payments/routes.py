"""
Payments Routes - مسارات إدارة المدفوعات
"""
from flask import render_template, redirect, url_for, flash, request, send_file, jsonify
from flask_login import login_required, current_user
from app.blueprints.payments import payments_bp
from app.models.payment import Payment
from app.models.booking import Booking
from app.models.audit_log import AuditLog
from app.utils.email_sender import send_otp_email, send_payment_receipt
from app import db
from datetime import datetime
import json
import csv


@payments_bp.route('/')
@login_required
def list_payments():
    """عرض قائمة المدفوعات"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_payments():
        return redirect(url_for('auth.unauthorized'))
    
    # الفلترة حسب الحالة
    status_filter = request.args.get('status', '')
    
    query = Payment.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    payments = query.order_by(Payment.created_at.desc()).limit(100).all()
    
    return render_template('payments/list.html', payments=payments, status_filter=status_filter)


@payments_bp.route('/add/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def add_payment(booking_id):
    """إضافة دفعة لحجز (مع التكامل البنكي)"""
    from app.blueprints.payments.forms import PaymentForm
    from app.utils.bank_engine import BankEngine
    from app.models.pending_payment import PendingPayment
    from app.utils.email_sender import send_otp_email
    import random
    import hashlib
    import time

    if not current_user.can_manage_payments():
        return redirect(url_for('auth.unauthorized'))
    
    booking = Booking.query.get_or_404(booking_id)
    form = PaymentForm()
    
    # تعبئة القيم الافتراضية
    if request.method == 'GET':
        form.amount.data = booking.amount_due
    
    if form.validate_on_submit():
        amount = form.amount.data
        payment_method = form.payment_method.data
        
        # التحقق المنطقي (Logical Validation)
        if amount <= 0:
            flash('المبلغ يجب أن يكون أكبر من صفر', 'danger')
            return render_template('payments/add.html', form=form, booking=booking)
            
        if amount > booking.amount_due:
             flash(f'تنبيه: المبلغ المدفوع ({amount}) أكبر من المستحق ({booking.amount_due})', 'warning')

        # 1. معالجة الدفع بالبطاقة (تكامل بنكي)
        if payment_method == 'card':
            card_number = form.card_number.data # سنفترض أن الحقل يحتوي الرقم كاملاً في هذا السيناريو أو يتم تعديله ليقبل الرقم كاملاً
            # ملاحظة: سنستخدم card_number مؤقتاً كرقم الحساب الكامل للمحاكاة
            
            # أ. التحقق من البنك
            is_valid, msg, bank_email = BankEngine.verify_account_and_balance(card_number, amount)
            
            if not is_valid:
                flash(f'فشلت العملية البنكية: {msg}', 'danger')
                return render_template('payments/add.html', form=form, booking=booking)
            
            # ب. إنشاء معاملة معلقة (Pending)
            otp = str(random.randint(100000, 999999))
            otp_hash = hashlib.sha256(otp.encode()).hexdigest()
            expires_at = int(time.time()) + 300 # 5 minutes
            
            pending_txn = PendingPayment(
                booking_id=booking.id,
                amount=amount,
                account_number=card_number, # في الواقع يجب تشفيره
                payment_method='card',
                otp_hash=otp_hash,
                otp_expires_at=expires_at,
                email=bank_email
            )
            
            db.session.add(pending_txn)
            db.session.commit()
            
            # ج. إرسال OTP
            if send_otp_email(bank_email, otp):
                flash('تم قبول البطاقة. يرجى إدخال رمز التحقق المرسل لبريد العميل لإتمام الخصم.', 'success')
                return redirect(url_for('payments.verify_payment_otp', pending_id=pending_txn.id))
            else:
                db.session.delete(pending_txn)
                db.session.commit()
                flash('تعذر إرسال رمز التحقق. العملية ألغيت.', 'danger')
                return render_template('payments/add.html', form=form, booking=booking)

        # 2. معالجة الدفع النقدي/تحويل (فوري)
        payment = Payment(
            booking_id=booking.id,
            amount=amount,
            payment_method=payment_method,
            payment_date=datetime.utcnow(),
            status='completed',
            notes=form.notes.data,
            processed_by_id=current_user.id # Changed from created_by_id to processed_by_id
        )
        
        if payment_method == 'transfer':
            payment.payment_reference = form.transaction_reference.data # Changed from payment_reference to transaction_reference
        elif payment_method == 'card':
             # Fallback if logic changes (shouldn't reach here)
             payment.card_last_four = form.card_number.data[-4:] # Changed from card_last_four to card_number
        
        db.session.add(payment)
        booking.add_payment(amount)
        db.session.commit()
        
        AuditLog.log_action(current_user, 'create', 'payment', f'إضافة دفعة: {amount} ({payment_method})', 'Payment', payment.id, ip_address=request.remote_addr) # Added ip_address
        
        # إرسال فاتورة للعميل إذا كان لديه بريد إلكتروني
        if booking.customer.email:
            send_payment_receipt(booking.customer.email, payment)
            
        flash('تم إضافة الدفع بنجاح', 'success')
        return redirect(url_for('bookings.view_booking', booking_id=booking.id))

    return render_template('payments/add.html', form=form, booking=booking)


@payments_bp.route('/verify-otp/<int:pending_id>', methods=['GET', 'POST'])
@login_required
def verify_payment_otp(pending_id):
    """التحقق من OTP للدفع وإتمام الخصم"""
    from app.models.pending_payment import PendingPayment
    from app.utils.bank_engine import BankEngine
    import hashlib
    import time
    
    pending_txn = PendingPayment.query.get_or_404(pending_id)
    
    if request.method == 'POST':
        otp_input = request.form.get('otp_code', '').strip()
        
        # 1. Check Expiry
        if int(time.time()) > pending_txn.otp_expires_at:
            db.session.delete(pending_txn)
            db.session.commit()
            flash('انتهت صلاحية الرمز. العملية ألغيت.', 'danger')
            return redirect(url_for('bookings.view_booking', booking_id=pending_txn.booking_id))
            
        # 2. Check Hash
        if hashlib.sha256(otp_input.encode()).hexdigest() == pending_txn.otp_hash:
            # 3. Execute Deduction (Real transaction)
            if BankEngine.process_transaction(pending_txn.account_number, pending_txn.amount):
                # Success Logic
                payment = Payment(
                    booking_id=pending_txn.booking_id,
                    amount=pending_txn.amount,
                    payment_method='card',
                    payment_date=datetime.utcnow(),
                    status='completed',
                    card_last_four=pending_txn.account_number[-4:], # Store only last 4
                    notes="تم الدفع عبر البطاقة إلكترونياً",
                    processed_by_id=current_user.id
                )
                
                db.session.add(payment)
                
                # Update booking
                booking = Booking.query.get(pending_txn.booking_id)
                booking.add_payment(pending_txn.amount)
                
                # Delete pending
                db.session.delete(pending_txn)
                db.session.commit()
                
                AuditLog.log_action(current_user, 'create', 'payment', f'دفع إلكتروني ناجح: {pending_txn.amount}', 'Payment', payment.id, ip_address=request.remote_addr)
                
                # إرسال فاتورة للعميل (نستخدم بريد الحساب البنكي أو بريد العميل في الفندق)
                customer_email = booking.customer.email or pending_txn.email
                if customer_email:
                    send_payment_receipt(customer_email, payment)

                flash('✅ تم خصم المبلغ بنجاح وتسجيل الدفع.', 'success')
                return redirect(url_for('bookings.view_booking', booking_id=booking.id))
            else:
                 flash('⚠️ فشل الخصم من البنك! يرجى المحاولة مرة أخرى أو مراجعة البنك.', 'danger')
        else:
            flash('رمز التحقق خاطئ', 'danger')

    # Mask email for display
    email = pending_txn.email
    masked = email[0:2] + "***" + email[email.find('@'):]
    
    return render_template('payments/verify_otp.html', pending_id=pending_id, amount=pending_txn.amount, email_masked=masked)


@payments_bp.route('/cancel-otp/<int:pending_id>')
@login_required
def cancel_payment_otp(pending_id):
    from app.models.pending_payment import PendingPayment
    pending_txn = PendingPayment.query.get_or_404(pending_id)
    booking_id = pending_txn.booking_id
    
    db.session.delete(pending_txn)
    db.session.commit()
    
    flash('تم إلغاء عملية الدفع.', 'info')
    return redirect(url_for('bookings.view_booking', booking_id=booking_id))

@payments_bp.route('/api/lookup-card')
@login_required
def lookup_card_api():
    """API للبحث عن صاحب البطاقة تلقائياً"""
    from app.utils.bank_engine import BankEngine
    card_number = request.args.get('card_number')
    if not card_number:
        return jsonify({'found': False})
    
    details = BankEngine.get_account_details(card_number)
    if details:
        return jsonify({'found': True, 'holder_name': details['holder_name']})
    else:
        return jsonify({'found': False})

@payments_bp.route('/resend-receipt/<int:payment_id>', methods=['POST'])
@login_required
def resend_receipt(payment_id):
    """إعادة إرسال الفاتورة لبريد محدد"""
    from app.utils.email_sender import send_payment_receipt
    payment = Payment.query.get_or_404(payment_id)
    email = request.form.get('email')
    
    if not email:
        flash('يرجى إدخال بريد إلكتروني صحيح', 'warning')
        return redirect(url_for('payments.view_payment', payment_id=payment.id))
    
    if send_payment_receipt(email, payment):
        flash(f'تم إعادة إرسال الفاتورة بنجاح إلى {email}', 'success')
    else:
        flash('فشل إرسال الفاتورة. يرجى التحقق من إعدادات البريد.', 'danger')
        
    return redirect(url_for('payments.view_payment', payment_id=payment.id))

@payments_bp.route('/view/<int:payment_id>')
@login_required
def view_payment(payment_id):
    """عرض تفاصيل دفعة"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_payments():
        return redirect(url_for('auth.unauthorized'))
    
    payment = Payment.query.get_or_404(payment_id)
    
    return render_template('payments/view.html', payment=payment)


@payments_bp.route('/invoice/<int:payment_id>')
@login_required
def invoice(payment_id):
    """طباعة فاتورة"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_payments():
        return redirect(url_for('auth.unauthorized'))
    
    payment = Payment.query.get_or_404(payment_id)
    
    return render_template('payments/invoice.html', payment=payment)


@payments_bp.route('/refund/<int:payment_id>', methods=['GET', 'POST'])
@login_required
def refund_payment(payment_id):
    """استرداد دفعة"""
    # التحقق من الصلاحيات (المدير فقط)
    if not current_user.is_admin():
        return redirect(url_for('auth.unauthorized'))
    
    payment = Payment.query.get_or_404(payment_id)
    
    if payment.is_refunded:
        flash('تم استرداد هذه الدفعة مسبقاً', 'warning')
        return redirect(url_for('payments.view_payment', payment_id=payment_id))
    
    if request.method == 'POST':
        refund_amount = float(request.form.get('refund_amount', 0))
        refund_reason = request.form.get('refund_reason', '').strip()
        
        # التحقق من المبلغ
        if refund_amount <= 0 or refund_amount > payment.amount:
            flash('مبلغ الاسترداد غير صحيح', 'danger')
            return render_template('payments/refund.html', payment=payment)
        
        # معالجة الاسترداد
        payment.process_refund(refund_amount, refund_reason, user_id=current_user.id)
        
        # تحديث حالة دفع الحجز
        booking = payment.booking
        booking.amount_paid -= refund_amount
        booking.amount_due += refund_amount
        
        if booking.amount_due > 0:
            booking.payment_status = 'partial' if booking.amount_paid > 0 else 'pending'
        
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='refund',
            action_type='payment',
            description=f'استرداد دفعة {payment.invoice_number} بمبلغ {refund_amount}',
            target_type='Payment',
            target_id=payment.id,
            target_name=payment.invoice_number,
            ip_address=request.remote_addr
        )
        
        flash(f'تم استرداد {refund_amount:.2f} ريال بنجاح', 'success')
        return redirect(url_for('payments.view_payment', payment_id=payment_id))

    return render_template('payments/refund.html', payment=payment)


@payments_bp.route('/export')
@login_required
def export_payments():
    """تصدير المدفوعات إلى CSV"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_payments():
        return redirect(url_for('auth.unauthorized'))

    # الحصول على الفلاتر من request
    status_filter = request.args.get('status', '')

    query = Payment.query

    if status_filter:
        query = query.filter_by(status=status_filter)

    payments = query.order_by(Payment.created_at.desc()).all()

    # إنشاء ملف CSV في الذاكرة
    output = io.StringIO()
    writer = csv.writer(output)

    # كتابة رأس الملف
    writer.writerow([
        'رقم الفاتورة',
        'رقم الحجز',
        'اسم العميل',
        'المبلغ',
        'طريقة الدفع',
        'الحالة',
        'تاريخ الدفع',
        'معالج بواسطة'
    ])

    # كتابة البيانات
    for payment in payments:
        writer.writerow([
            payment.invoice_number,
            payment.booking.booking_number if payment.booking else '',
            payment.booking.customer.full_name if payment.booking and payment.booking.customer else '',
            f"{payment.amount:.2f}",
            payment.get_payment_method_display(),
            payment.get_status_display(),
            payment.payment_date.strftime('%Y-%m-%d %H:%M') if payment.payment_date else '',
            payment.processed_by.username if payment.processed_by else ''
        ])

    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='export',
        action_type='payment',
        description='تصدير تقرير المدفوعات',
        target_type='Report',
        target_name='payments_report',
        ip_address=request.remote_addr
    )

    # إعادة الملف
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8-sig')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'payments_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

