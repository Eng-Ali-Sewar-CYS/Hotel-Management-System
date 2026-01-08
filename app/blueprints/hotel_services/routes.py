from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.blueprints.hotel_services import hotel_services_bp
from app.models.service_item import ServiceItem
from app.models.service_request import ServiceRequest
from app.models.audit_log import AuditLog
from app import db
from datetime import datetime

@hotel_services_bp.route('/requests')
@login_required
def list_requests():
    """عرض جميع طلبات الخدمات (المطعم، المغسلة، إلخ)"""
    if not current_user.has_permission('view_system_settings'): # مؤقتاً نستخدم صلاحية الإدارة أو نضيف واحدة جديدة
        return redirect(url_for('dashboard.index'))
    
    status_filter = request.args.get('status', 'pending')
    if status_filter == 'all':
        requests = ServiceRequest.query.order_by(ServiceRequest.order_time.desc()).all()
    else:
        requests = ServiceRequest.query.filter_by(status=status_filter).order_by(ServiceRequest.order_time.desc()).all()
        
    return render_template('hotel_services/requests.html', requests=requests, current_status=status_filter)

@hotel_services_bp.route('/request/<int:request_id>/update-status', methods=['POST'])
@login_required
def update_request_status(request_id):
    """تحديث حالة الطلب (قيد التنفيذ، تم التوصيل، إلخ)"""
    req = ServiceRequest.query.get_or_404(request_id)
    new_status = request.form.get('status')
    
    if new_status in ['pending', 'preparing', 'delivered', 'cancelled']:
        old_status = req.status
        req.status = new_status
        db.session.commit()
        
        # تسجيل في سجل التدقيق
        AuditLog.log_action(
            user=current_user,
            action='update',
            action_type='service_request',
            description=f"تغيير حالة طلب الخدمة #{req.id} من {old_status} إلى {new_status}",
            target_type='ServiceRequest',
            target_id=req.id,
            ip_address=request.remote_addr
        )
        
        flash(f'تم تحديث حالة الطلب #{req.id} بنجاح', 'success')
    else:
        flash('حالة غير صالحة', 'danger')
        
    return redirect(url_for('hotel_services.list_requests'))

@hotel_services_bp.route('/menu')
@login_required
def list_items():
    """إدارة قائمة الطعام والخدمات المتوفرة"""
    if not current_user.has_permission('view_system_settings'):
        return redirect(url_for('dashboard.index'))
        
    items = ServiceItem.query.all()
    return render_template('hotel_services/items.html', items=items)

@hotel_services_bp.route('/item/add', methods=['GET', 'POST'])
@login_required
def add_item():
    """إضافة عنصر جديد للقائمة (طعام، خدمة)"""
    if not current_user.has_permission('view_system_settings'):
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price', 0))
        category = request.form.get('category')
        
        item = ServiceItem(
            name=name,
            description=description,
            price=price,
            category=category,
            is_available=True
        )
        db.session.add(item)
        db.session.commit()
        
        flash(f'تم إضافة {name} بنجاح إلى القائمة', 'success')
        return redirect(url_for('hotel_services.list_items'))
        
    return render_template('hotel_services/add_item.html')

@hotel_services_bp.route('/item/<int:item_id>/toggle', methods=['POST'])
@login_required
def toggle_item_availability(item_id):
    """تغيير حالة توفر عنصر (متاح/غير متاح)"""
    item = ServiceItem.query.get_or_404(item_id)
    item.is_available = not item.is_available
    db.session.commit()
    
    status = "متاح" if item.is_available else "غير متاح"
    flash(f'تم تغيير حالة {item.name} إلى {status}', 'info')
    return redirect(url_for('hotel_services.list_items'))
