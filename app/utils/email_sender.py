import smtplib
import os
from email.mime.text import MIMEText
from flask import current_app
from dotenv import load_dotenv

# تحميل متغيرات البيئة من ملف .env
load_dotenv()

def send_otp_email(to_email, otp_code):
    """
    إرسال بريد إلكتروني حقيقي باستخدام الإعدادات من ملف .env
    """
    # إعادة تحميل المتغيرات للتأكد من قراءة التحديثات الأخيرة بدون إعادة تشغيل (محاولة)
    load_dotenv(override=True)
    
    SMTP_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('MAIL_PORT', 587))
    SENDER_EMAIL = os.getenv('MAIL_USERNAME')
    SENDER_PASSWORD = os.getenv('MAIL_PASSWORD')
    
    # التحقق فقط من وجود القيم وليس محتواها
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("❌ Error: Email credentials are missing or empty in .env file!")
        return False
    
    msg = MIMEText(f"""
    <html>
        <body style="font-family: Arial, sans-serif; text-align: center; direction: rtl;">
            <h2>رمز التحقق من البريد الإلكتروني</h2>
            <p>مرحباً،</p>
            <p>لاكمال تسجيل العميل، يرجى استخدام الرمز التالي:</p>
            <h1 style="color: #0d6efd; letter-spacing: 5px;">{otp_code}</h1>
            <p style="color: red;">هذا الرمز صالح لمدة 5 دقائق فقط.</p>
        </body>
    </html>
    """, "html")
    
    msg["Subject"] = "رمز التحقق (OTP)"
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_email

    try:
        # محاولة الاتصال والارسال (تتطلب بيانات صحيحة)
        # ملاحظة: إذا فشل الاتصال سنقوم بطباعة الكود في الكونسول كإجراء احتياطي
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"✅ Email sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        # تم إلغاء طباعة الكود احتياطياً لضمان أمن النظام وعدم الاعتماد على وسائل غير رسمية
        return False

def send_payment_receipt(to_email, payment):
    """
    إرسال فاتورة دفع احترافية للنزيل
    """
    load_dotenv(override=True)
    SENDER_EMAIL = os.getenv('MAIL_USERNAME')
    SENDER_PASSWORD = os.getenv('MAIL_PASSWORD')
    
    if not SENDER_EMAIL or not SENDER_PASSWORD:
        print("❌ Error: Email credentials are missing or empty in .env file for receipt!")
        return False

    # استخراج البيانات اللازمة من كائن الدفع والحجز
    booking = payment.booking
    customer = booking.customer
    
    html_content = f"""
    <html dir="rtl" lang="ar">
        <body style="font-family: Arial, sans-serif; background-color: #f8f9fa; padding: 20px;">
            <div style="max-width: 600px; margin: auto; background: white; border-radius: 10px; border: 1px solid #dee2e6; overflow: hidden;">
                <div style="background-color: #198754; color: white; padding: 20px; text-align: center;">
                    <h2>إيصال استلام مبلغ</h2>
                    <p>شكراً لتعاملك مع فندقنا</p>
                </div>
                <div style="padding: 20px;">
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">رقم الفاتورة:</td>
                            <td style="padding: 8px; text-align: left; font-weight: bold;">{payment.invoice_number}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">اسم النزيل:</td>
                            <td style="padding: 8px; text-align: left;">{customer.full_name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">رقم الحجز:</td>
                            <td style="padding: 8px; text-align: left;">{booking.booking_number}</td>
                        </tr>
                        <tr style="border-top: 2px solid #eee; border-bottom: 2px solid #eee; background-color: #fcfcfc;">
                            <td style="padding: 15px; font-size: 1.2em;">المبلغ المدفوع:</td>
                            <td style="padding: 15px; text-align: left; font-size: 1.5em; color: #198754; font-weight: bold;">{payment.amount} {payment.currency}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">طريقة الدفع:</td>
                            <td style="padding: 8px; text-align: left;">{payment.get_payment_method_display()}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; color: #6c757d;">التاريخ والوقت:</td>
                            <td style="padding: 8px; text-align: left;">{payment.payment_date.strftime('%Y-%m-%d %H:%M')}</td>
                        </tr>
                    </table>
                    
                    <div style="margin-top: 20px; padding: 10px; background-color: #e9ecef; border-radius: 5px; text-align: center;">
                        <span style="color: #495057;">الحالة: <strong>مكتملة (مدفوعة)</strong></span>
                    </div>
                </div>
                <div style="background-color: #f8f9fa; padding: 15px; text-align: center; color: #6c757d; font-size: 0.8em;">
                    <p>نظام إدارة الفندق الذكي - جميع الحقوق محفوظة</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"إيصال دفع فاتورة رقم {payment.invoice_number}"
    msg["From"] = f"نظام إدارة الفندق <{SENDER_EMAIL}>"
    msg["To"] = to_email
    msg["Reply-To"] = SENDER_EMAIL
    
    # إضافة نسخة نصية سادة (Plain Text) لزيادة الموثوقية لدى خوادم البريد
    text_content = f"تم استلام مبلغ {payment.amount} ريال للفاتورة {payment.invoice_number}"
    
    part1 = MIMEText(text_content, "plain", "utf-8")
    part2 = MIMEText(html_content, "html", "utf-8")
    
    msg.attach(part1)
    msg.attach(part2)

    try:
        SMTP_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
        SMTP_PORT = int(os.getenv('MAIL_PORT', 587))
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"✅ Payment receipt sent successfully to {to_email} for invoice {payment.invoice_number}")
        return True
    except Exception as e:
        print(f"❌ Failed to send receipt: {e}")
        return False
