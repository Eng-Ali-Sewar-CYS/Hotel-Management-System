#!/usr/bin/env python3
"""
إعداد الخادم للعمل عبر الإنترنت
Hotel Management System - Online Server Setup
"""

import os
import sys
import subprocess
import json
import time
from pathlib import Path

def install_tunnel_tool(tool_name="localtunnel"):
    """تثبيت أداة tunnel بديلة لـ ngrok"""
    print(f"🔧 فحص تثبيت {tool_name}...")

    try:
        if tool_name == "localtunnel":
            result = subprocess.run(['lt', '--version'], capture_output=True, text=True)
        elif tool_name == "serveo":
            result = subprocess.run(['ssh', '-V'], capture_output=True, text=True)
        else:
            result = subprocess.run([tool_name, '--version'], capture_output=True, text=True)

        if result.returncode == 0:
            print(f"✅ {tool_name} متاح")
            return True
    except FileNotFoundError:
        pass

    print(f"📥 تثبيت {tool_name}...")
    try:
        if tool_name == "localtunnel":
            # تثبيت localtunnel
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'localtunnel'], check=True)
            print("✅ تم تثبيت localtunnel")
            print("💡 استخدم: lt --port 5000")
            return True
        elif tool_name == "serveo":
            print("✅ SSH متاح (لـ serveo)")
            print("💡 استخدم: ssh -R 80:localhost:5000 serveo.net")
            return True
        else:
            print(f"❌ أداة {tool_name} غير مدعومة")
            return False

    except Exception as e:
        print(f"❌ خطأ في تثبيت {tool_name}: {e}")
        return False

def install_ngrok():
    """تثبيت ngrok إذا لم يكن موجوداً (قد لا يعمل في بعض الدول)"""
    print("🔧 فحص تثبيت ngrok...")
    print("⚠️  تنبيه: ngrok قد يكون محظوراً في بعض الدول")

    try:
        result = subprocess.run(['ngrok', 'version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ ngrok مثبت بالفعل")
            return True
    except FileNotFoundError:
        pass

    print("📥 تثبيت ngrok...")
    try:
        # تحميل ngrok (يمكنك تغيير الرابط حسب نظام التشغيل)
        ngrok_url = "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip"

        # تحميل وتثبيت (هذا مثال بسيط - قد تحتاج إلى wget أو curl)
        print("يرجى تحميل ngrok من: https://ngrok.com/download")
        print("ثم استخرج الملف وضعه في مجلد يمكن الوصول إليه من PATH")
        print("⚠️  أو استخدم البدائل أدناه إذا كان محظوراً")
        return False

    except Exception as e:
        print(f"❌ خطأ في تثبيت ngrok: {e}")
        return False

def setup_ngrok():
    """إعداد ngrok للخادم"""
    print("🌐 إعداد ngrok للوصول عبر الإنترنت...")

    # فحص إذا كان Flask يعمل
    print("🔍 فحص تشغيل الخادم...")
    try:
        import requests
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code == 200:
            print("✅ الخادم يعمل على localhost:5000")
        else:
            print("⚠️ الخادم لا يستجيب - تأكد من تشغيله أولاً")
            print("python run.py")
            return False
    except:
        print("❌ الخادم غير متاح على localhost:5000")
        print("قم بتشغيل: python run.py")
        return False

    # تشغيل ngrok
    print("🚀 تشغيل ngrok...")
    try:
        # تشغيل ngrok في الخلفية
        ngrok_process = subprocess.Popen(
            ['ngrok', 'http', '5000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        # انتظار قليل للحصول على URL
        time.sleep(3)

        # الحصول على URL من ngrok API
        try:
            response = requests.get("http://localhost:4040/api/tunnels", timeout=5)
            data = response.json()
            public_url = data['tunnels'][0]['public_url']
            print(f"🎉 الخادم متاح الآن على: {public_url}")
            return public_url
        except:
            print("⚠️ لا يمكن الحصول على URL تلقائياً")
            print("افتح المتصفح على: http://localhost:4040")
            print("وانسخ الـ URL من هناك")
            return None

    except FileNotFoundError:
        print("❌ ngrok غير مثبت")
        print("قم بتثبيته أولاً من: https://ngrok.com/download")
        return False
    except Exception as e:
        print(f"❌ خطأ في تشغيل ngrok: {e}")
        return False

def update_android_config(ngrok_url):
    """تحديث تكوين التطبيق الأندرويد"""
    if not ngrok_url:
        return

    config_file = Path("hotel_android_java/app/src/main/java/com/hotel/guestapp/network/Config.java")

    if config_file.exists():
        content = config_file.read_text()
        # استبدال URL
        new_content = content.replace(
            'public static final String NGROK_URL = "https://your-ngrok-url.ngrok.io/";',
            f'public static final String NGROK_URL = "{ngrok_url}";'
        )

        # تغيير getBaseUrl ليستخدم NGROK_URL
        new_content = new_content.replace(
            'return PRODUCTION_URL; // غير إلى DEVELOPMENT_URL للتطوير المحلي',
            'return NGROK_URL; // للتطوير عبر الإنترنت'
        )

        config_file.write_text(new_content)
        print("✅ تم تحديث تكوين التطبيق الأندرويد")
    else:
        print("❌ ملف التكوين غير موجود")

def create_ngrok_config():
    """إنشاء ملف تكوين ngrok"""
    config_content = """# ngrok configuration file
authtoken: YOUR_AUTH_TOKEN_HERE  # احصل على token من https://dashboard.ngrok.com

tunnels:
  hotel-server:
    proto: http
    addr: 5000
    bind_tls: true
    hostname: your-subdomain.ngrok.io  # اختياري - للحصول على domain ثابت
"""

    config_file = Path("ngrok.yml")
    if not config_file.exists():
        config_file.write_text(config_content)
        print("📄 تم إنشاء ملف تكوين ngrok: ngrok.yml")
        print("⚠️  تحتاج إلى:")
        print("   1. الحصول على auth token من: https://dashboard.ngrok.com")
        print("   2. استبدال YOUR_AUTH_TOKEN_HERE في الملف")
    else:
        print("📄 ملف ngrok.yml موجود بالفعل")

def create_startup_script():
    """إنشاء سكريبت لتشغيل الخادم عبر الإنترنت"""
    script_content = """#!/bin/bash
# سكريبت تشغيل الخادم عبر الإنترنت

echo "🏨 بدء تشغيل نظام إدارة الفنادق عبر الإنترنت"
echo "==============================================="

# فحص إذا كان ngrok مثبت
if ! command -v ngrok &> /dev/null; then
    echo "❌ ngrok غير مثبت"
    echo "قم بتحميله من: https://ngrok.com/download"
    exit 1
fi

# فحص إذا كان Python مثبت
if ! command -v python &> /dev/null; then
    echo "❌ Python غير مثبت"
    exit 1
fi

# تشغيل الخادم Flask في الخلفية
echo "🚀 تشغيل خادم Flask..."
python run.py &
FLASK_PID=$!

# انتظار قليل لتشغيل Flask
sleep 3

# تشغيل ngrok
echo "🌐 تشغيل ngrok..."
ngrok http 5000 &
NGROK_PID=$!

# انتظار قليل للحصول على URL
sleep 5

# عرض المعلومات
echo ""
echo "✅ الخادم يعمل الآن!"
echo "🌐 لمعرفة URL العام: http://localhost:4040"
echo ""
echo "📱 لتحديث التطبيق الأندرويد:"
echo "   1. انسخ الـ URL من ngrok"
echo "   2. حدث Config.java في التطبيق"
echo ""
echo "🛑 لإيقاف الخادم اضغط Ctrl+C"

# انتظار إيقاف المستخدم
trap "echo '🛑 إيقاف الخادم...'; kill $FLASK_PID $NGROK_PID; exit" INT
wait
"""

    script_file = Path("start_online_server.sh")
    script_file.write_text(script_content)
    script_file.chmod(0o755)  # جعل الملف قابل للتنفيذ

    print("📄 تم إنشاء سكريبت التشغيل: start_online_server.sh")
    print("🔧 للتشغيل: ./start_online_server.sh")

def main():
    print("🌐 إعداد نظام إدارة الفنادق للعمل عبر الإنترنت")
    print("=" * 60)

    # تثبيت ngrok
    if not install_ngrok():
        print("⚠️ يرجى تثبيت ngrok يدوياً من https://ngrok.com/download")
        return

    # إنشاء ملفات التكوين
    create_ngrok_config()
    create_startup_script()

    print("\n📋 الخطوات التالية:")
    print("1. احصل على auth token من ngrok: https://dashboard.ngrok.com")
    print("2. أضف الـ token إلى ملف ngrok.yml")
    print("3. شغل السكريبت: ./start_online_server.sh")
    print("4. انسخ الـ URL من ngrok وحدث Config.java في التطبيق الأندرويد")
    print("5. أعد بناء التطبيق الأندرويد")

    print("\n💡 نصائح:")
    print("- لـ domain ثابت: اشترك في ngrok paid plan")
    print("- للإنتاج: استخدم خدمة استضافة مثل AWS, DigitalOcean, أو Heroku")
    print("- تأكد من إعداد HTTPS في الإنتاج")

if __name__ == "__main__":
    main()
