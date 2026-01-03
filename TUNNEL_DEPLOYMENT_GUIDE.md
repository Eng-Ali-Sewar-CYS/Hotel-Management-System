# 📚 دليل النشر عبر الأنفاق (Tunnel Deployment Guide)

## نظرة عامة

هذا الدليل يوضح كيفية نشر نظام إدارة الفنادق وإتاحته عبر الإنترنت باستخدام خدمات الأنفاق المجانية، مما يسمح لتطبيق الأندرويد بالاتصال بالخادم المحلي من أي مكان.

---

## 🛠️ خيارات النشر المتاحة

### 1. Cloudflare Tunnel (موصى به)
- **المميزات:** سريع، موثوق، مجاني، HTTPS تلقائي
- **مناسب لـ:** الاستخدام الإنتاجي

### 2. LocalTunnel
- **المميزات:** سهل الإعداد، لا يحتاج تسجيل
- **مناسب لـ:** الاختبار السريع

### 3. Playit.gg
- **المميزات:** جيد للشبكات المقيدة
- **مناسب لـ:** المناطق ذات القيود الشبكية

---

## 🚀 الإعداد السريع

### الخطوة 1: تشغيل الخادم المحلي

```bash
# تفعيل البيئة الافتراضية
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# تشغيل الخادم على المنفذ 5555
python run.py
```

### الخطوة 2: اختيار خدمة النفق

#### Cloudflare Tunnel

```bash
# تثبيت cloudflared
npx -y cloudflared tunnel --url http://127.0.0.1:5555
```

سيظهر رابط مثل: `https://random-words.trycloudflare.com`

#### LocalTunnel

```bash
# تشغيل مباشر
npx -y localtunnel --port 5555

# أو
lt --port 5555
```

### الخطوة 3: تحديث تطبيق الأندرويد

```java
// في ملف Config.java
public static final String BASE_URL = "https://your-tunnel-url.com";
```

---

## ⚙️ التكوين للإنتاج

### متغيرات البيئة (.env)

```env
# Email Configuration (للإشعارات و OTP)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_USE_TLS=True

# API Security
API_KEY=hotel-guest-app-2026-secure-key
JWT_SECRET_KEY=your-super-secret-jwt-key

# Database (اختياري - PostgreSQL)
DATABASE_URL=postgresql://user:pass@host:5432/hotel_db
```

### إعداد Gmail لإرسال OTP

1. تفعيل **2-Step Verification** في حساب Google
2. إنشاء **App Password** من: https://myaccount.google.com/apppasswords
3. استخدام App Password في ملف `.env`

---

## 🔒 ملاحظات أمنية

> ⚠️ **تحذير:** الأنفاق المجانية مناسبة للتطوير والاختبار فقط.

### للإنتاج الفعلي:

1. **استخدم VPS أو خادم سحابي** (AWS, DigitalOcean, etc.)
2. **احصل على شهادة SSL** حقيقية
3. **استخدم Reverse Proxy** (Nginx, Caddy)
4. **فعّل Firewall** وقيود IP
5. **غيّر كلمات المرور الافتراضية**

---

## 📱 اختبار الاتصال

### من المتصفح

```
https://your-tunnel-url.com/api/v1/health
```

يجب أن تظهر:
```json
{
  "status": "healthy",
  "service": "hotel-api"
}
```

### من التطبيق

1. افتح تطبيق الأندرويد
2. حاول تسجيل الدخول أو عرض الغرف
3. تحقق من وصول الإشعارات

---

## 🐛 استكشاف الأخطاء

| المشكلة | الحل |
|---------|------|
| فشل الاتصال | تحقق من تشغيل الخادم المحلي |
| خطأ 401 | تحقق من API Key في التطبيق |
| عدم وصول OTP | تحقق من إعدادات البريد في `.env` |
| رابط لا يعمل | أعد تشغيل خدمة النفق |

---

## 📞 الدعم

للمساعدة أو الاستفسارات:
- 📧 24164164@su.edu.ye
- 🌐 GitHub Issues

---

*تم التحديث: يناير 2026*
