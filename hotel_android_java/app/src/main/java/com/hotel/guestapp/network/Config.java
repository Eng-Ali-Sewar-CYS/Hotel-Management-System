package com.hotel.guestapp.network;

/**
 * ملف التكوين للتطبيق
 * يحتوي على إعدادات الخادم والتطبيق
 * Configuration file for the Hotel Guest App
 */
public class Config {
    // =====================================================
    // إعدادات الخادم - Server Configuration
    // =====================================================
    
    // Cloudflare Tunnel URL (Stable Public Access)
    public static final String CLOUDFLARE_URL = "https://priority-fact-suppliers-pharmacology.trycloudflare.com/";
    
    // Playit.gg Tunnel URL (Current fallback)
    public static final String PLAYIT_TUNNEL_URL = "http://star-unworried.gl.at.ply.gg:2935/";
    
    // Production URL (for future cloud deployment)
    public static final String PRODUCTION_URL = "https://your-hotel-server.com/";
    
    // Local Development URL
    public static final String DEVELOPMENT_URL = "http://10.0.2.2:5555/"; // Android emulator localhost
    public static final String LOCAL_NETWORK_URL = "http://192.168.1.100:5555/"; // Local network IP
    
    // Legacy URLs
    public static final String NGROK_URL = "https://your-ngrok-url.ngrok.io/";

    // =====================================================
    // Active Configuration - Change this to switch servers
    // =====================================================
    private static final String ACTIVE_URL = CLOUDFLARE_URL;

    /**
     * الحصول على URL الخادم الحالي
     * Get the current server URL
     */
    public static String getBaseUrl() {
        return ACTIVE_URL;
    }

    // =====================================================
    // Connection Timeouts - Extended for tunnel latency
    // =====================================================
    public static final int CONNECTION_TIMEOUT = 60; // ثواني - increased for tunnel
    public static final int READ_TIMEOUT = 60; // ثواني
    public static final int WRITE_TIMEOUT = 60; // ثواني

    // =====================================================
    // Security Configuration
    // =====================================================
    public static final boolean ENABLE_SSL_PINNING = false; // Set true for production
    public static final boolean ENABLE_CERTIFICATE_VALIDATION = true;
    
    // API Key for additional authentication (optional)
    public static final String API_KEY_HEADER = "X-API-Key";
    public static final String API_KEY = "hotel-guest-app-2026-secure-key";
}
