"""
Auth Routes - مسارات المصادقة
تسجيل الدخول والخروج
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.blueprints.auth import auth_bp
from app.models.user import User
from app.models.audit_log import AuditLog
from app import db
from datetime import datetime


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """صفحة تسجيل الدخول"""
    # إذا كان المستخدم مسجل دخول، توجيهه للوحة التحكم
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not username or not password:
            flash('الرجاء إدخال اسم المستخدم وكلمة المرور', 'danger')
            return render_template('auth/login.html')
        
        # البحث عن المستخدم
        user = User.query.filter_by(username=username).first()
        
        # التحقق من كلمة المرور
        if user and user.check_password(password):
            # التحقق من أن الحساب نشط
            if not user.is_active:
                flash('حسابك غير نشط. الرجاء التواصل مع الإدارة', 'warning')
                AuditLog.log_login(None, ip_address=request.remote_addr, success=False)
                return render_template('auth/login.html')
            
            # التحقق من القفل المؤقت
            if user.locked_until and user.locked_until > datetime.utcnow():
                flash('حسابك مقفل مؤقتاً. حاول لاحقاً', 'danger')
                return render_template('auth/login.html')
            
            # تسجيل الدخول
            login_user(user, remember=remember)
            
            # تحديث معلومات آخر تسجيل دخول
            user.last_login = datetime.utcnow()
            user.last_login_ip = request.remote_addr
            user.failed_login_attempts = 0
            user.locked_until = None
            db.session.commit()
            
            # تسجيل في سجل التدقيق
            AuditLog.log_login(user, ip_address=request.remote_addr, success=True)
            
            flash(f'مرحباً {user.full_name}!', 'success')
            
            # التوجيه للصفحة المطلوبة أو لوحة التحكم
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('dashboard.index'))
        
        else:
            # تسجيل محاولة فاشلة
            if user:
                user.failed_login_attempts += 1
                # قفل الحساب بعد 5 محاولات فاشلة
                if user.failed_login_attempts >= 5:
                    from datetime import timedelta
                    user.locked_until = datetime.utcnow() + timedelta(minutes=30)
                    flash('تم قفل حسابك مؤقتاً لمدة 30 دقيقة بسبب محاولات تسجيل دخول فاشلة', 'danger')
                db.session.commit()
            
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'danger')
            AuditLog.log_login(None, ip_address=request.remote_addr, success=False)
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """تسجيل الخروج"""
    # تسجيل في سجل التدقيق
    AuditLog.log_logout(current_user, ip_address=request.remote_addr)
    
    logout_user()
    flash('تم تسجيل الخروج بنجاح', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """تغيير كلمة المرور"""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # التحقق من كلمة المرور الحالية
        if not current_user.check_password(current_password):
            flash('كلمة المرور الحالية غير صحيحة', 'danger')
            return render_template('auth/change_password.html')
        
        # التحقق من تطابق كلمة المرور الجديدة
        if new_password != confirm_password:
            flash('كلمات المرور الجديدة غير متطابقة', 'danger')
            return render_template('auth/change_password.html')
        
        # التحقق من قوة كلمة المرور
        if len(new_password) < 8:
            flash('كلمة المرور يجب أن تكون 8 أحرف على الأقل', 'danger')
            return render_template('auth/change_password.html')
        
        # تغيير كلمة المرور
        current_user.set_password(new_password)
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='change_password',
            action_type='auth',
            description='تغيير كلمة المرور',
            ip_address=request.remote_addr
        )
        
        flash('تم تغيير كلمة المرور بنجاح', 'success')
        return redirect(url_for('dashboard.index'))
    
    return render_template('auth/change_password.html')


@auth_bp.route('/unauthorized')
def unauthorized():
    """صفحة عدم التصريح"""
    return render_template('auth/unauthorized.html'), 403

