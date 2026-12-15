package org.accessproof.mobile

import android.graphics.Bitmap
import android.graphics.Matrix
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import android.hardware.camera2.CameraCharacteristics
import android.util.Size
import android.view.Surface
import androidx.activity.ComponentActivity
import androidx.camera.camera2.interop.Camera2CameraInfo
import androidx.camera.camera2.interop.ExperimentalCamera2Interop
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.ImageProxy
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.core.content.ContextCompat
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.sqrt

fun upright(bitmap: Bitmap, degrees: Int): Bitmap {
    if (degrees == 0) return bitmap
    return Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height,
        Matrix().apply { postRotate(degrees.toFloat()) }, false)
}

// Preview is drawn from the actual analysis buffer, so no second lens crop,
// aspect-ratio conversion or preview mirroring can shift the saved polygon.
class Camera(
    private val host: ComponentActivity,
    private val receive: (Photo) -> Unit,
    private val failure: (String) -> Unit
) : SensorEventListener {
    val metrics = Metrics(host.applicationContext)
    private val executor = Executors.newSingleThreadExecutor()
    private val ui = ContextCompat.getMainExecutor(host)
    private val sensorManager = checkNotNull(host.getSystemService(SensorManager::class.java))
    private var provider: ProcessCameraProvider? = null
    private val queued = AtomicBoolean(false)
    private val meter = QualityMeter()
    private val anchorRequest = AtomicBoolean(false)
    @Volatile private var gyro: Float? = null
    @Volatile private var closed = false
    private var analysis: ImageAnalysis? = null

    @OptIn(ExperimentalCamera2Interop::class)
    @Suppress("DEPRECATION")
    fun start() {
        val future = ProcessCameraProvider.getInstance(host)
        future.addListener({
            if (closed) return@addListener
            try {
                val cameraProvider = future.get()
                provider = cameraProvider
                val useCase = ImageAnalysis.Builder()
                    .setTargetRotation(host.window.decorView.display?.rotation ?: Surface.ROTATION_0)
                    .setTargetResolution(Size(640, 480))
                    .setOutputImageFormat(ImageAnalysis.OUTPUT_IMAGE_FORMAT_RGBA_8888)
                    .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                    .build()
                analysis = useCase
                val camera = cameraProvider.bindToLifecycle(host, CameraSelector.DEFAULT_BACK_CAMERA, useCase)
                val info = Camera2CameraInfo.from(camera.cameraInfo)
                val clock = info.getCameraCharacteristic(CameraCharacteristics.SENSOR_INFO_TIMESTAMP_SOURCE)
                metrics.start(clock == CameraCharacteristics.SENSOR_INFO_TIMESTAMP_SOURCE_REALTIME)
                sensorManager.getDefaultSensor(Sensor.TYPE_GYROSCOPE)?.let {
                    sensorManager.registerListener(this, it, SensorManager.SENSOR_DELAY_GAME)
                }
                useCase.setAnalyzer(executor, ::analyze)
            } catch (_: Exception) {
                failure("Back camera unavailable. Check permission and close other camera apps.")
            }
        }, ui)
    }

    @Volatile private var anchorEnabled = false
    fun resetAnchor(enable: Boolean = false) {
        anchorEnabled = enable
        anchorRequest.set(true)
    }

    private fun analyze(proxy: ImageProxy) {
        try {
            if (closed) return
            val timestamp = proxy.imageInfo.timestamp
            metrics.event("frame", timestamp)
            if (queued.get()) return
            val time = System.currentTimeMillis()
            val image = upright(proxy.toBitmap(), proxy.imageInfo.rotationDegrees)
            if (anchorRequest.getAndSet(false)) meter.anchorHere(anchorEnabled)
            val quality = meter.measure(image.sample(SAMPLE), gyro)
            val frame = Photo(image, time, timestamp, quality)
            queued.set(true)
            ui.execute {
                try { if (!closed) receive(frame) } finally { queued.set(false) }
            }
        } catch (_: Exception) {
            ui.execute { if (!closed) failure("Cannot read camera frames. Reopen the camera.") }
        } finally {
            proxy.close()
        }
    }

    override fun onSensorChanged(event: SensorEvent) {
        val (x, y, z) = event.values
        gyro = sqrt(x*x + y*y + z*z)
    }
    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit

    fun close() {
        closed = true
        sensorManager.unregisterListener(this)
        analysis?.let { it.clearAnalyzer(); provider?.unbind(it) }
        executor.shutdown()
        metrics.close()
    }
}

// Called on main. The interpreter has exactly one worker and no frame queue.
// A new generation invalidates even in-flight results on retake or exit.
class Scan(
    private val host: ComponentActivity,
    private val camera: Camera,
    private val polygon: List<Point>,
    private val message: (Photo, String, String) -> Unit,
    private val finished: (Observation, Long) -> Unit
) {
    private val worker = Executors.newSingleThreadExecutor()
    private var detector: Detector? = null
    private var busy = false
    private var generation = 0
    private val grouper = Grouper()
    private var chosen: Photo? = null
    private var hits = emptyList<Hit>()
    private var ids = emptyList<Int>()
    private var firstNs = 0L
    private var lastNs = 0L
    private var count = 0
    var running = false
        private set

    fun begin() {
        generation++
        camera.resetAnchor(true)
        running = true
        grouper.reset()
        chosen = null
        hits = emptyList()
        ids = emptyList()
        count = 0
        lastNs = 0L
    }

    fun interrupt() {
        generation++
        running = false
        camera.resetAnchor()
    }

    fun consider(photo: Photo) {
        if (!running || busy || photo.frameNs - lastNs < 180_000_000L) return
        val token = generation
        busy = true
        lastNs = photo.frameNs
        worker.execute {
            val result = runCatching {
                val model = detector ?: Detector(host.applicationContext).also { detector = it }
                camera.metrics.event("inference", photo.frameNs)
                model.detect(photo.image).filter { overlaps(polygon, it.box) }
            }
            host.runOnUiThread {
                busy = false
                if (generation != token) return@runOnUiThread
                val candidates = result.getOrElse {
                    interrupt()
                    message(photo, "Detector unavailable (${it.javaClass.simpleName}). Retry or record manually.", "retake")
                    return@runOnUiThread
                }
                if (count++ == 0) firstNs = photo.frameNs
                val indices = grouper.add(candidates, photo.frameNs)
                if (chosen == null || candidates.size >= hits.size) {
                    chosen = photo
                    hits = candidates
                    ids = indices
                }
                if (count < WINDOW) {
                    message(photo, "$count / $WINDOW frames · ${candidates.size} candidates in view", "inference")
                } else {
                    running = false
                    val tracks = grouper.describe(hits, ids)
                    finished(Observation(chosen!!, classify(true, count, tracks), tracks, lastNs - firstNs), lastNs)
                }
            }
        }
    }

    fun close() {
        interrupt()
        worker.execute { detector?.close() }
        worker.shutdown()
    }
}
