"""
Users Routes - مسارات إدارة المستخدمين
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.blueprints.users import users_bp
from app.models.user import User
from app.models.audit_log import AuditLog
from app import db


@users_bp.route('/')
@login_required
def list_users():
    """عرض قائمة المستخدمين"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_users():
        return redirect(url_for('auth.unauthorized'))
    
    # الحصول على جميع المستخدمين
    users = User.query.order_by(User.created_at.desc()).all()
    
    return render_template('users/list.html', users=users)


@users_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_user():
    """إضافة مستخدم جديد"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_users():
        return redirect(url_for('auth.unauthorized'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        role = request.form.get('role', 'staff')
        password = request.form.get('password', '')
        
        # التحقق من البيانات
        if not all([username, email, full_name, password]):
            flash('الرجاء ملء جميع الحقول المطلوبة', 'danger')
            return render_template('users/add.html')
        
        # التحقق من عدم تكرار اسم المستخدم
        if User.query.filter_by(username=username).first():
            flash('اسم المستخدم موجود بالفعل', 'danger')
            return render_template('users/add.html')
        
        # التحقق من عدم تكرار البريد الإلكتروني
        if User.query.filter_by(email=email).first():
            flash('البريد الإلكتروني موجود بالفعل', 'danger')
            return render_template('users/add.html')
        
        # إنشاء المستخدم
        user = User(
            username=username,
            email=email,
            full_name=full_name,
            phone=phone,
            role=role,
            is_active=True,
            created_by=current_user.id
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='create',
            action_type='user',
            description=f'إضافة مستخدم جديد: {username}',
            target_type='User',
            target_id=user.id,
            target_name=username,
            ip_address=request.remote_addr
        )
        
        flash(f'تم إضافة المستخدم {full_name} بنجاح', 'success')
        return redirect(url_for('users.list_users'))
    
    return render_template('users/add.html')


@users_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    """تعديل مستخدم"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_users():
        return redirect(url_for('auth.unauthorized'))
    
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        user.email = request.form.get('email', '').strip()
        user.full_name = request.form.get('full_name', '').strip()
        user.phone = request.form.get('phone', '').strip()
        user.role = request.form.get('role', 'staff')
        user.is_active = request.form.get('is_active') == 'on'
        
        # تحديث كلمة المرور إذا تم إدخالها
        new_password = request.form.get('password', '').strip()
        if new_password:
            user.set_password(new_password)
        
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='update',
            action_type='user',
            description=f'تعديل مستخدم: {user.username}',
            target_type='User',
            target_id=user.id,
            target_name=user.username,
            ip_address=request.remote_addr
        )
        
        flash(f'تم تحديث بيانات {user.full_name} بنجاح', 'success')
        return redirect(url_for('users.list_users'))
    
    return render_template('users/edit.html', user=user)


@users_bp.route('/delete/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    """حذف مستخدم"""
    # التحقق من الصلاحيات
    if not current_user.can_manage_users():
        return redirect(url_for('auth.unauthorized'))
    
    user = User.query.get_or_404(user_id)
    
    # منع حذف نفسه
    if user.id == current_user.id:
        flash('لا يمكنك حذف حسابك الخاص', 'danger')
        return redirect(url_for('users.list_users'))
    
    username = user.username
    
    # حذف المستخدم
    db.session.delete(user)
    db.session.commit()
    
    # تسجيل في سجل التدقيق
    AuditLog.log_action(
        user=current_user,
        action='delete',
        action_type='user',
        description=f'حذف مستخدم: {username}',
        target_type='User',
        target_id=user_id,
        target_name=username,
        ip_address=request.remote_addr
    )
    
    flash(f'تم حذف المستخدم {username} بنجاح', 'success')
    return redirect(url_for('users.list_users'))


@users_bp.route('/profile')
@login_required
def profile():
    """عرض الملف الشخصي"""
    return render_template('users/profile.html', user=current_user)

