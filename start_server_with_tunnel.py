#!/usr/bin/env python3
"""
تشغيل الخادم مع tunnel عبر الإنترنت
Start server with internet tunnel
"""

import os
import sys
import subprocess
import time
import signal
import atexit

def start_flask_server():
    """تشغيل خادم Flask"""
    print("🏨 بدء تشغيل خادم Flask...")
    flask_process = subprocess.Popen(
        [sys.executable, 'run.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)  # انتظار تشغيل الخادم
    return flask_process

def start_localtunnel():
    """تشغيل LocalTunnel"""
    print("🌐 تشغيل LocalTunnel...")
    try:
        lt_process = subprocess.Popen(
            ['lt', '--port', '5000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return lt_process
    except FileNotFoundError:
        print("❌ LocalTunnel غير مثبت")
        print("تثبيته: pip install localtunnel")
        return None

def start_serveo():
    """تشغيل Serveo"""
    print("🌐 تشغيل Serveo...")
    try:
        serveo_process = subprocess.Popen(
            ['ssh', '-R', '80:localhost:5000', 'serveo.net'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return serveo_process
    except FileNotFoundError:
        print("❌ SSH غير متاح")
        return None

def start_cloudflared():
    """تشغيل Cloudflare Tunnel"""
    print("🌐 تشغيل Cloudflare Tunnel...")
    try:
        cf_process = subprocess.Popen(
            ['cloudflared', 'tunnel', '--url', 'http://localhost:5000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return cf_process
    except FileNotFoundError:
        print("❌ cloudflared غير مثبت")
        return None

def start_playit():
    """تشغيل Playit.gg"""
    print("🎮 Playit.gg - يحتاج إعداد يدوي")
    print("💡 تأكد من تشغيل برنامج Playit.gg وإعداد tunnel للمنفذ 5000")
    print("🔗 انسخ الـ URL من البرنامج واستخدم: python update_android_url.py [URL]")
    print()
    print("⏳ انتظار... (اضغط Ctrl+C للإيقاف)")
    try:
        # انتظار يدوي - المستخدم يحتاج لإعداد playit.gg بنفسه
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 تم الإيقاف")
        return None

def monitor_output(process, name):
    """مراقبة output العملية والبحث عن URL"""
    url_found = False

    def read_output():
        nonlocal url_found
        for line in iter(process.stdout.readline, ''):
            if line.strip():
                print(f"[{name}] {line.strip()}")
                # البحث عن URLs
                if not url_found:
                    if 'https://' in line:
                        if '.loca.lt' in line or '.serveo.net' in line or '.trycloudflare.com' in line:
                            url = line.strip().split()[-1]  # آخر كلمة في السطر
                            print(f"\n🎉 🌐 الخادم متاح عبر الإنترنت على:")
                            print(f"   {url}")
                            print(f"\n📱 📲 لتحديث التطبيق الأندرويد:")
                            print(f"   python update_android_url.py {url}")
                            print(f"\n🔗 يمكنك أيضاً فتح الرابط في المتصفح للتأكد")
                            url_found = True

    return read_output

def cleanup_processes(processes):
    """إنهاء جميع العمليات"""
    print("\n🛑 إنهاء العمليات...")
    for process in processes:
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()

def main():
    print("🌐 تشغيل الخادم مع tunnel عبر الإنترنت")
    print("=" * 60)
    print("الخيارات المتاحة:")
    print("1. LocalTunnel (pip install localtunnel)")
    print("2. Serveo (مجاني - يستخدم SSH)")
    print("3. Cloudflare Tunnel (تحميل من موقع Cloudflare)")
    print("4. Playit.gg (برنامج منفصل - domain ثابت مجاني)")
    print()

    tunnel_choice = input("اختر طريقة الـ tunnel (1-4): ").strip()

    # تحديد نوع الـ tunnel
    if tunnel_choice == '1':
        tunnel_name = "LocalTunnel"
        tunnel_func = start_localtunnel
    elif tunnel_choice == '2':
        tunnel_name = "Serveo"
        tunnel_func = start_serveo
    elif tunnel_choice == '3':
        tunnel_name = "Cloudflare"
        tunnel_func = start_cloudflared
    elif tunnel_choice == '4':
        tunnel_name = "Playit.gg"
        tunnel_func = start_playit
    else:
        print("❌ اختيار غير صحيح")
        return

    # بدء الخادم
    flask_process = start_flask_server()
    if not flask_process:
        return

    # بدء الـ tunnel
    tunnel_process = tunnel_func()
    if not tunnel_process:
        flask_process.terminate()
        return

    # تسجيل دالة التنظيف
    processes = [flask_process, tunnel_process]
    atexit.register(cleanup_processes, processes)

    print(f"\n✅ تم تشغيل الخادم مع {tunnel_name}")
    print("📡 جاري البحث عن الـ URL العام...")
    print("💡 اضغط Ctrl+C للإيقاف")
    print()

    # مراقبة الـ output
    monitor_func = monitor_output(tunnel_process, tunnel_name)

    try:
        # تشغيل مراقبة الـ output في thread منفصل
        import threading
        monitor_thread = threading.Thread(target=monitor_func, daemon=True)
        monitor_thread.start()

        # انتظار الإيقاف
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n👋 تم إيقاف الخادم بواسطة المستخدم")
    except Exception as e:
        print(f"\n❌ خطأ: {e}")
    finally:
        cleanup_processes(processes)

if __name__ == "__main__":
    main()
