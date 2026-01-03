#!/usr/bin/env python3
"""
إعداد سريع لـ Playit.gg
Quick Playit.gg setup for Yemen users
"""

import os
import sys
import subprocess
import time

def check_server():
    """فحص تشغيل الخادم"""
    print("🔍 فحص الخادم...")
    try:
        import requests
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code == 200:
            print("✅ الخادم يعمل على localhost:5000")
            return True
        else:
            print("❌ الخادم لا يرد - شغل python run.py أولاً")
            return False
    except:
        print("❌ الخادم غير متاح - شغل python run.py أولاً")
        return False

def show_playit_instructions():
    """عرض تعليمات Playit.gg"""
    print("🎮 إعداد Playit.gg - الطريقة الأسهل لليمن!")
    print("=" * 60)
    print()
    print("📝 خطوات الإعداد:")
    print("1. 📥 حمل البرنامج من: https://playit.gg/download")
    print("2. 🚀 شغل البرنامج")
    print("3. 📧 أنشئ حساب مجاني (أدخل بريدك الإلكتروني)")
    print("4. ➕ اضغط 'Add Tunnel' أو 'إضافة نفق'")
    print("5. 🔌 اختر 'Local TCP' وأدخل المنفذ: 5000")
    print("6. 🌐 انسخ الـ URL الذي يظهر (مثل: https://abc123.playit.gg)")
    print()
    print("🔗 بعد الحصول على URL:")
    print(f"python update_android_url.py [الـ URL]")
    print()
    print("📱 ثم أعد بناء التطبيق:")
    print("cd hotel_android_java && ./gradlew build")
    print()
    print("✅ مميزات Playit.gg:")
    print("   • مجاني تماماً")
    print("   • domain ثابت (لا يتغير)")
    print("   • يعمل في اليمن بدون VPN")
    print("   • سرعة ممتازة")
    print("   • لا يحتاج تثبيت إضافي")
    print()
    print("🎯 Playit.gg هو الأفضل لك!")

def test_connection(url):
    """اختبار الاتصال بالـ URL"""
    if not url:
        return

    print(f"🧪 اختبار الاتصال بـ: {url}")
    try:
        import requests
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            print("✅ الاتصال ناجح!")
            print("📱 يمكنك الآن استخدام التطبيق من أي مكان")
        else:
            print(f"⚠️ الاتصال يعمل لكن Status: {response.status_code}")
    except Exception as e:
        print(f"❌ خطأ في الاتصال: {e}")

def main():
    print("🎮 إعداد سريع لـ Playit.gg")
    print("مناسب للمستخدمين في اليمن")
    print("=" * 50)

    # فحص الخادم
    if not check_server():
        print()
        print("💡 شغل الخادم أولاً:")
        print("python run.py")
        return

    print()
    show_playit_instructions()

    print()
    url = input("🔗 أدخل الـ URL من Playit.gg (أو اتركه فارغاً للاختبار لاحقاً): ").strip()

    if url:
        if not url.startswith(('http://', 'https://')):
            url = f"https://{url}"

        # تحديث التطبيق
        print("
🔧 تحديث التطبيق الأندرويد..."        try:
            subprocess.run([sys.executable, "update_android_url.py", url], check=True)
            print("✅ تم تحديث التطبيق!")
        except subprocess.CalledProcessError:
            print("❌ خطأ في تحديث التطبيق")

        # اختبار الاتصال
        print("
🧪 اختبار الاتصال..."        test_connection(url)

        print("
📱 الخطوات التالية:"        print("1. أعد بناء التطبيق: cd hotel_android_java && ./gradlew build"        print("2. ثبت التطبيق على هاتفك"        print("3. جرب التطبيق من أي مكان!"
    else:
        print("
💡 عندما تحصل على URL من Playit.gg:"        print("python quick_playit_setup.py"        print("ثم أدخل الـ URL")

if __name__ == "__main__":
    main()
