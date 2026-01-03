#!/usr/bin/env python3
"""
تحديث URL الخادم في التطبيق الأندرويد
Update Android App Server URL
"""

import sys
from pathlib import Path

def update_server_url(new_url):
    """تحديث URL الخادم في Config.java"""
    config_file = Path("hotel_android_java/app/src/main/java/com/hotel/guestapp/network/Config.java")

    if not config_file.exists():
        print("❌ ملف Config.java غير موجود")
        return False

    # قراءة المحتوى الحالي
    content = config_file.read_text()

    # التأكد من صحة URL
    if not new_url.startswith(('http://', 'https://')):
        new_url = f"https://{new_url}"

    # استبدال URL
    old_line = 'public static final String NGROK_URL = "https://your-ngrok-url.ngrok.io/";'
    new_line = f'public static final String NGROK_URL = "{new_url}";'

    if old_line in content:
        content = content.replace(old_line, new_line)
        config_file.write_text(content)
        print(f"✅ تم تحديث URL الخادم إلى: {new_url}")
        return True
    else:
        print("⚠️ لم يتم العثور على السطر المطلوب - قد يكون محدث بالفعل")
        return False

def main():
    print("🔧 تحديث URL الخادم في التطبيق الأندرويد")
    print("=" * 50)

    if len(sys.argv) > 1:
        new_url = sys.argv[1]
    else:
        new_url = input("أدخل URL الخادم الجديد: ").strip()

    if update_server_url(new_url):
        print("\n📱 الخطوات التالية:")
        print("1. أعد بناء التطبيق: cd hotel_android_java && ./gradlew build")
        print("2. ثبت التطبيق على هاتفك")
        print("3. اختبر الاتصال")
        print("\n🎉 جاهز للاستخدام عبر الإنترنت!")
    else:
        print("❌ فشل في التحديث")

if __name__ == "__main__":
    main()
