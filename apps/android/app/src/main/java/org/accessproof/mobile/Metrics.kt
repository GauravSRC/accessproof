package org.accessproof.mobile

import android.content.Context
import android.os.*
import android.util.Log
import android.view.View
import org.json.JSONObject
import java.util.UUID
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

class Metrics(private val context: Context) {
    private val session = UUID.randomUUID().toString()
    private val sampler = Executors.newSingleThreadScheduledExecutor()
    private val battery = checkNotNull(context.getSystemService(BatteryManager::class.java))
    private val power = checkNotNull(context.getSystemService(PowerManager::class.java))

    fun event(event: String, frame: Long? = null, fields: JSONObject = JSONObject()) {
        if (!BuildConfig.DEBUG) return
        fields.put("session", session).put("event", event).put("tNs", SystemClock.elapsedRealtimeNanos())
        if (frame != null) fields.put("frameNs", frame)
        Log.i("AccessProof", fields.toString())
    }

    fun start(realtime: Boolean) {
        event("start", fields = JSONObject().put("realtime", realtime))
        if (BuildConfig.DEBUG) sampler.scheduleWithFixedDelay({
            val batteryPct = battery.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)
            val status = if (Build.VERSION.SDK_INT >= 29) power.currentThermalStatus else -1
            event("resources", fields = JSONObject().put("pssKb", Debug.getPss())
                .put("batteryPct", batteryPct).put("thermal", status))
        }, 0, 5, TimeUnit.SECONDS)
    }

    fun feedback(view: View, frame: Long, kind: String) {
        if (!BuildConfig.DEBUG) return
        val supported = Build.VERSION.SDK_INT >= 29 && view.isHardwareAccelerated
        fun record(submitted: Boolean) = event("feedback", frame,
            JSONObject().put("kind", kind).put("submitted", submitted))
        if (Build.VERSION.SDK_INT >= 29 && supported) {
            view.viewTreeObserver.registerFrameCommitCallback { record(true) }
        } else record(false)
    }

    fun close() {
        sampler.shutdownNow()
        event("stop")
    }
}
