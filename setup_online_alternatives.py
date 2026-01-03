#!/usr/bin/env python3
"""
بدائل لـ ngrok للدول المحظور فيها ngrok
Alternatives to ngrok for countries where ngrok is blocked
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path

def install_localtunnel():
    """تثبيت LocalTunnel"""
    print("📥 تثبيت LocalTunnel...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'localtunnel'], check=True)
        print("✅ تم تثبيت LocalTunnel بنجاح")
        return True
    except Exception as e:
        print(f"❌ خطأ في التثبيت: {e}")
        print("تثبيت يدوي: npm install -g localtunnel")
        return False

def install_cloudflared():
    """تثبيت Cloudflare Tunnel"""
    print("📥 تثبيت Cloudflare Tunnel...")
    try:
        # تحميل cloudflared حسب النظام
        import platform
        system = platform.system().lower()

        if system == "windows":
            url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
            filename = "cloudflared.exe"
        elif system == "linux":
            url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"
            filename = "cloudflared"
        elif system == "darwin":  # macOS
            url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-darwin-amd64"
            filename = "cloudflared"
        else:
            print(f"❌ نظام {system} غير مدعوم")
            return False

        print(f"تحميل من: {url}")

        # تحميل باستخدام curl أو wget
        try:
            subprocess.run(['curl', '-L', url, '-o', filename], check=True)
        except:
            try:
                subprocess.run(['wget', url, '-O', filename], check=True)
            except:
                print("❌ تحتاج إلى curl أو wget")
                print(f"قم بتحميل يدوياً من: {url}")
                return False

        # جعل الملف قابل للتنفيذ (ليس windows)
        if system != "windows":
            os.chmod(filename, 0o755)

        print(f"✅ تم تحميل cloudflared إلى: {filename}")
        print("💡 انقل الملف إلى مجلد في PATH")
        return True

    except Exception as e:
        print(f"❌ خطأ في تحميل cloudflared: {e}")
        return False

def setup_playit():
    """إعداد Playit.gg"""
    print("🌐 إعداد Playit.gg...")
    print("💡 Playit.gg يعطيك domain ثابت مجاناً ويعمل في جميع الدول!")
    print()

    # فحص الخادم
    try:
        import requests
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code != 200:
            print("❌ الخادم غير متاح - شغل python run.py أولاً")
            return False
    except:
        print("❌ الخادم غير متاح - شغل python run.py أولاً")
        return False

    print("📝 خطوات إعداد Playit.gg:")
    print("1. 📥 حمل البرنامج من: https://playit.gg/download")
    print("2. 🚀 شغل البرنامج وأنشئ حساب مجاني")
    print("3. ➕ اضغط 'Add Tunnel' أو 'إضافة نفق'")
    print("4. 🔌 اختر Local TCP وأدخل المنفذ: 5000")
    print("5. 🌐 انسخ الـ URL الذي يظهر (مثل: https://abc123.playit.gg)")
    print()
    print("🔗 بعد الحصول على URL:")
    print("python update_android_url.py [الـ URL]")
    print()
    print("✅ مميزات Playit.gg:")
    print("   - مجاني تماماً")
    print("   - domain ثابت (لا يتغير)")
    print("   - يعمل في جميع الدول")
    print("   - لا يحتاج VPN")
    print("   - سرعة ممتازة")
    return True

def setup_localtunnel():
    """إعداد LocalTunnel"""
    print("🌐 إعداد LocalTunnel...")

    # فحص الخادم
    try:
        import requests
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code != 200:
            print("❌ الخادم غير متاح - شغل python run.py أولاً")
            return False
    except:
        print("❌ الخادم غير متاح - شغل python run.py أولاً")
        return False

    # تثبيت إذا لم يكن موجوداً
    try:
        subprocess.run(['lt', '--version'], capture_output=True, check=True)
    except:
        if not install_localtunnel():
            return False

    print("🚀 تشغيل LocalTunnel...")
    print("📝 انسخ الـ URL عندما تظهر")

    try:
        # تشغيل localtunnel
        lt_process = subprocess.Popen(
            ['lt', '--port', '5000', '--subdomain', 'hotel-app-demo'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # انتظار وطباعة الـ output
        time.sleep(2)

        for line in iter(lt_process.stdout.readline, ''):
            if line.strip():
                print(f"📡 {line.strip()}")
                if 'https://' in line and '.loca.lt' in line:
                    url = line.strip()
                    print(f"\n🎉 الخادم متاح على: {url}")
                    print(f"\n📱 لتحديث التطبيق:\npython update_android_url.py {url}")
                    break

        # الحفاظ على العملية تعمل
        lt_process.wait()

    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف LocalTunnel")
        lt_process.terminate()
    except Exception as e:
        print(f"❌ خطأ: {e}")
        return False

    return True

def setup_cloudflared():
    """إعداد Cloudflare Tunnel"""
    print("🌐 إعداد Cloudflare Tunnel...")

    # فحص الخادم
    try:
        import requests
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code != 200:
            print("❌ الخادم غير متاح - شغل python run.py أولاً")
            return False
    except:
        print("❌ الخادم غير متاح - شغل python run.py أولاً")
        return False

    # فحص cloudflared
    try:
        subprocess.run(['cloudflared', 'version'], capture_output=True, check=True)
    except:
        if not install_cloudflared():
            return False

    print("🚀 تشغيل Cloudflare Tunnel...")
    print("📝 انسخ الـ URL عندما تظهر")

    try:
        cf_process = subprocess.Popen(
            ['cloudflared', 'tunnel', '--url', 'http://localhost:5000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # انتظار وطباعة الـ output
        time.sleep(3)

        for line in iter(cf_process.stdout.readline, ''):
            if line.strip():
                print(f"📡 {line.strip()}")
                if 'https://' in line and '.trycloudflare.com' in line:
                    url = line.strip()
                    print(f"\n🎉 الخادم متاح على: {url}")
                    print(f"\n📱 لتحديث التطبيق:\npython update_android_url.py {url}")
                    break

        cf_process.wait()

    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف Cloudflare Tunnel")
        cf_process.terminate()
    except Exception as e:
        print(f"❌ خطأ: {e}")
        return False

    return True

def setup_serveo():
    """إعداد Serveo (لا يحتاج تثبيت)"""
    print("🌐 إعداد Serveo...")
    print("💡 Serveo يستخدم SSH المدمج في النظام")

    # فحص الخادم
    try:
        import requests
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code != 200:
            print("❌ الخادم غير متاح - شغل python run.py أولاً")
            return False
    except:
        print("❌ الخادم غير متاح - شغل python run.py أولاً")
        return False

    print("🚀 تشغيل Serveo...")
    print("📝 انسخ الـ URL عندما تظهر")

    try:
        serveo_process = subprocess.Popen(
            ['ssh', '-R', '80:localhost:5000', 'serveo.net'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # انتظار وطباعة الـ output
        time.sleep(3)

        for line in iter(serveo_process.stdout.readline, ''):
            if line.strip():
                print(f"📡 {line.strip()}")
                if 'https://' in line and '.serveo.net' in line:
                    url = line.strip()
                    print(f"\n🎉 الخادم متاح على: {url}")
                    print(f"\n📱 لتحديث التطبيق:\npython update_android_url.py {url}")
                    break

        serveo_process.wait()

    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف Serveo")
        serveo_process.terminate()
    except Exception as e:
        print(f"❌ خطأ: {e}")
        return False

    return True

def create_vps_setup_guide():
    """إنشاء دليل إعداد VPS رخيص"""
    guide = """# 🚀 إعداد VPS رخيص كبديل لـ ngrok

## الخيارات الرخيصة:

### 1. Contabo ($4.99/شهر) - الأفضل لليمن
- موقع: https://contabo.com
- خطة: VPS S (4GB RAM, 2 vCPU)
- موقع الخادم: أوروبا/أمريكا

### 2. Hetzner ($3.79/شهر)
- موقع: https://hetzner.com
- خطة: CX11 (2GB RAM, 1 vCPU)

### 3. DigitalOcean ($6/شهر)
- موقع: https://digitalocean.com
- خطة: Basic (1GB RAM, 1 vCPU)

## خطوات الإعداد:

### 1. شراء VPS
\`\`\`bash
# بعد الشراء، ستحصل على:
# - IP العام
# - اسم المستخدم: root
# - كلمة المرور
\`\`\`

### 2. الاتصال بالخادم
\`\`\`bash
# Windows: استخدم PuTTY أو PowerShell
ssh root@YOUR_SERVER_IP

# Linux/Mac:
ssh root@YOUR_SERVER_IP
\`\`\`

### 3. تثبيت المتطلبات
\`\`\`bash
# تحديث النظام
apt update && apt upgrade -y

# تثبيت Python و Git
apt install python3 python3-pip git -y

# تثبيت Node.js (اختياري للـ frontend)
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt-get install -y nodejs
\`\`\`

### 4. رفع المشروع
\`\`\`bash
# استنساخ المشروع
git clone YOUR_REPO_URL hotel-app
cd hotel-app

# تثبيت المتطلبات
pip3 install -r requirements.txt

# إعداد قاعدة البيانات
python3 setup.py

# تشغيل الخادم
python3 run.py
\`\`\`

### 5. إعداد Nginx (اختياري)
\`\`\`bash
# تثبيت Nginx
apt install nginx -y

# إنشاء ملف التكوين
nano /etc/nginx/sites-available/hotel-app
\`\`\`

**محتوى hotel-app:**
\`\`\`nginx
server {
    listen 80;
    server_name YOUR_SERVER_IP;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
\`\`\`

\`\`\`bash
# تفعيل الموقع
ln -s /etc/nginx/sites-available/hotel-app /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
\`\`\`

### 6. تحديث التطبيق الأندرويد
\`\`\`java
// في Config.java
public static final String PRODUCTION_URL = "http://YOUR_SERVER_IP/";
\`\`\`

## المميزات:
- ✅ غير محظور في أي دولة
- ✅ أداء أفضل من ngrok
- ✅ يمكن الاحتفاظ بنفس IP لسنوات
- ✅ أرخص من ngrok المدفوع

## التكلفة الشهرية:
- Contabo: $4.99
- Hetzner: $3.79
- DigitalOcean: $6

## نصيحة:
ابدأ بـ Contabo - أرخص وموثوق في الشرق الأوسط!
"""

    with open("VPS_SETUP_GUIDE.md", "w", encoding="utf-8") as f:
        f.write(guide)

    print("📄 تم إنشاء دليل إعداد VPS: VPS_SETUP_GUIDE.md")

def main():
    print("🌐 بدائل لـ ngrok للدول المحظور فيها ngrok")
    print("=" * 60)

    print("الخيارات المتاحة:")
    print("1. LocalTunnel (مجاني)")
    print("2. Serveo (مجاني)")
    print("3. Cloudflare Tunnel (مجاني)")
    print("4. Playit.gg (مجاني - domain ثابت)")
    print("5. VPS رخيص (رخيص وموثوق)")
    print()

    while True:
        choice = input("اختر الطريقة (1-5) أو 'q' للخروج: ").strip()

        if choice == '1':
            print("\n🚀 إعداد LocalTunnel...")
            setup_localtunnel()
            break
        elif choice == '2':
            print("\n🚀 إعداد Serveo...")
            setup_serveo()
            break
        elif choice == '3':
            print("\n🚀 إعداد Cloudflare Tunnel...")
            setup_cloudflared()
            break
        elif choice == '4':
            print("\n🎮 إعداد Playit.gg...")
            setup_playit()
            break
        elif choice == '5':
            print("\n🏗️ إنشاء دليل إعداد VPS...")
            create_vps_setup_guide()
            print("📖 اقرأ الملف: VPS_SETUP_GUIDE.md")
            break
        elif choice.lower() == 'q':
            print("👋 مع السلامة!")
            break
        else:
            print("❌ اختيار غير صحيح")

if __name__ == "__main__":
    main()
