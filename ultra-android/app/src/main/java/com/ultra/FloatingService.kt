package com.ultra

import android.app.Notification
import android.app.NotificationChannel
import android.app.Service
import android.content.Intent
import android.graphics.Color
import android.graphics.PixelFormat
import android.os.Handler
import android.os.IBinder
import android.view.Gravity
import android.view.WindowManager
import android.widget.TextView

class FloatingService : Service() {
    private var windowManager: WindowManager? = null
    private var bubble: TextView? = null
    private var bubbleAdded = false
    private var voiceManager: VoiceManager? = null
    private val api by lazy { UltraApi(BuildConfig.API_BASE_URL) }

    override fun onCreate() {
        super.onCreate()
        startForeground(NOTIFICATION_ID, createNotification())
        if (!android.provider.Settings.canDrawOverlays(this)) {
            stopSelf()
            return
        }

        voiceManager = VoiceManager(this) { text ->
            Thread {
                val response = api.chat(text)
                Handler(mainLooper).post { voiceManager?.speak(response) }
            }.start()
        }

        val manager = getSystemService(WINDOW_SERVICE) as WindowManager
        windowManager = manager
        val view = TextView(this).apply {
            text = "U"
            textSize = 22f
            gravity = Gravity.CENTER
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.rgb(20, 100, 220))
            setOnClickListener { voiceManager?.listen() }
        }
        bubble = view

        val params = WindowManager.LayoutParams(
            150, 150,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.END
            x = 32
            y = 180
        }
        try {
            manager.addView(view, params)
            bubbleAdded = true
        } catch (_: SecurityException) {
            stopSelf()
        } catch (_: RuntimeException) {
            stopSelf()
        }
    }

    private fun createNotification(): Notification {
        val channel = NotificationChannel(
            CHANNEL_ID, "ULTRA Assistant",
            android.app.NotificationManager.IMPORTANCE_LOW
        )
        getSystemService(android.app.NotificationManager::class.java)
            .createNotificationChannel(channel)
        return Notification.Builder(this, CHANNEL_ID)
            .setContentTitle("ULTRA is active")
            .setContentText("Tap the bubble to speak")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .build()
    }

    override fun onDestroy() {
        voiceManager?.release()
        if (bubbleAdded) {
            bubble?.let { view ->
                try {
                    windowManager?.removeView(view)
                } catch (_: IllegalArgumentException) {
                    // The system may already have removed the overlay.
                }
            }
        }
        bubbleAdded = false
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    companion object {
        private const val CHANNEL_ID = "ultra_service"
        private const val NOTIFICATION_ID = 1
    }
}
