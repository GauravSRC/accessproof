package org.accessproof.mobile

import android.Manifest
import android.graphics.BitmapFactory
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class CameraIntegrationTest {
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()

    @Test fun supportedObjectHasPlausibleLocationAfterNativePostprocessing() {
        val assets = instrumentation.context.assets
        // Downloaded only on the disposable CI runner, never packaged in the mobile app.
        assumeTrue(assets.list("")?.contains("bicycle-example.jpg") == true)
        val image = assets.open("bicycle-example.jpg").use { BitmapFactory.decodeStream(it)!! }
        val hits = Detector(instrumentation.targetContext).use { it.detect(image) }
        val expected = Box(.15f,.23f,.71f,.86f)
        assertTrue("Expected bicycle overlapping reference box, got $hits",
            hits.any { it.label == "bicycle" && it.box.iou(expected) > .45f })
    }

    @Test fun emulatorCameraReleasesAndRebinds() {
        val app = instrumentation.targetContext
        // Only grant camera access on the disposable emulator with the CI test fixture.
        assumeTrue(android.os.Build.FINGERPRINT.contains("generic") ||
            android.os.Build.MODEL.contains("sdk_gphone"))
        assumeTrue(instrumentation.context.assets.list("")?.contains("bicycle-example.jpg") == true)
        instrumentation.uiAutomation.grantRuntimePermission(app.packageName, Manifest.permission.CAMERA)
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            repeat(2) {
                val events = LinkedBlockingQueue<String>()
                lateinit var camera: Camera
                scenario.onActivity { activity ->
                    camera = Camera(activity, { photo ->
                        if (photo.image.width > 0 && photo.image.height > 0) events.offer("frame")
                    }, { events.offer(it) })
                    camera.start()
                }
                try {
                    repeat(4) { assertEquals("frame", events.poll(20, TimeUnit.SECONDS)) }
                } finally {
                    scenario.onActivity { camera.close() }
                }
                events.clear()
                assertNull("Late callback after close", events.poll(400, TimeUnit.MILLISECONDS))
            }
        }
    }
}
