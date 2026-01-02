"""
JWT Authentication Helper - مساعد التحقق برمز الـ JWT
Handles token generation and verification for mobile app clients.
"""
import jwt
from datetime import datetime, timedelta
from flask import current_app, request, jsonify
from functools import wraps
from app.models.customer import Customer

def generate_token(customer_id):
    """Generates a JWT token for a specific customer"""
    try:
        payload = {
            'exp': datetime.utcnow() + timedelta(days=30),  # Long lived for mobile apps
            'iat': datetime.utcnow(),
            'sub': customer_id
        }
        return jwt.encode(
            payload,
            current_app.config.get('SECRET_KEY'),
            algorithm='HS256'
        )
    except Exception as e:
        return str(e)

def token_required(f):
    """Decorator to protect API routes with JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # Check Authorization header: "Bearer <token>"
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(" ")[1]

        if not token:
            return jsonify({'message': 'مطلوب رمز التحقق (Token is missing)'}), 401

        try:
            data = jwt.decode(token, current_app.config.get('SECRET_KEY'), algorithms=["HS256"])
            current_customer = Customer.query.get(data['sub'])
            if not current_customer:
                return jsonify({'message': 'عميل غير معروف'}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'انتهت صلاحية الرمز، يرجى تسجيل الدخول مجدداً'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'رمز غير صالح'}), 401

        return f(current_customer, *args, **kwargs)

    return decorated
