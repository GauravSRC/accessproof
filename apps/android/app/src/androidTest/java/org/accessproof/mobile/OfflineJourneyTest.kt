package org.accessproof.mobile

import android.Manifest
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Real CameraX frames and real detector. Only run on the disposable offline emulator. */
@RunWith(AndroidJUnit4::class)
class OfflineJourneyTest {
    private fun views(root: View): List<View> {
        val all = mutableListOf(root)
        if (root is ViewGroup) for (i in 0 until root.childCount) all.addAll(views(root.getChildAt(i)))
        return all
    }

    @Test fun registerScanReviewAndReopenInAirplaneMode() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val app = instrumentation.targetContext
        assumeTrue(android.os.Build.FINGERPRINT.contains("generic") ||
            android.os.Build.MODEL.contains("sdk_gphone"))
        assumeTrue(instrumentation.context.assets.list("")?.contains("bicycle-example.jpg") == true)
        val airplane = android.provider.Settings.Global.getInt(
            app.contentResolver, android.provider.Settings.Global.AIRPLANE_MODE_ON, 0)
        assertEquals(1, airplane)
        instrumentation.uiAutomation.grantRuntimePermission(app.packageName, Manifest.permission.CAMERA)
        val checkpoint = "Offline test entrance"
        val note = "Synthetic emulator observation"
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            // Wait for lifecycle, camera and durable writes without assuming their latency.
            fun until(step: String, ready: (List<View>) -> Boolean) {
                val start = SystemClock.elapsedRealtime()
                var last = ""
                val prompts = linkedSetOf<String>()
                while (SystemClock.elapsedRealtime() - start < 30000) {
                    var done = false
                    scenario.onActivity { activity ->
                        val tree = views(activity.window.decorView)
                        tree.filterIsInstance<Feedback>().forEach { prompts.add(it.text.toString()) }
                        last = tree.filterIsInstance<TextView>().joinToString { it.text }
                        done = ready(tree)
                    }
                    if (done) return
                    SystemClock.sleep(100)
                }
                fail("Timeout at $step. Prompts: $prompts. Last screen: $last")
            }
            fun visible(label: String) = until(label) { tree ->
                tree.filterIsInstance<TextView>().any { it.text.startsWith(label) }
            }
            fun click(label: String) = until(label) { tree ->
                tree.filterIsInstance<Button>().firstOrNull { it.text.startsWith(label) }?.performClick() == true
            }
            fun enter(value: String) = until("text input") { tree ->
                tree.filterIsInstance<EditText>().firstOrNull()?.apply { setText(value) } != null
            }
            click("＋  Register checkpoint")
            enter(checkpoint)
            click("Open camera")
            visible("Hold still and check framing")
            click("Capture reference")
            until("outline") { tree ->
                val panel = tree.filterIsInstance<FrameView>().firstOrNull { it.onVertex != null }
                    ?: return@until false
                val image = panel.image ?: return@until false
                if (panel.width == 0 || panel.height == 0) return@until false
                val fit = Fit(image.width, image.height, panel.width, panel.height)
                for (point in listOf(Point(.1f,.1f), Point(.9f,.1f), Point(.9f,.9f), Point(.1f,.9f))) {
                    val p = fit.toView(point)
                    val t = SystemClock.uptimeMillis()
                    for (action in listOf(MotionEvent.ACTION_DOWN, MotionEvent.ACTION_UP)) {
                        val event = MotionEvent.obtain(t, t, action, p.x, p.y, 0)
                        try { panel.dispatchTouchEvent(event) } finally { event.recycle() }
                    }
                }
                assertEquals(4, panel.polygon.size)
                true
            }
            click("Save checkpoint")
            click("Inspect again")
            visible("Confirm the reference and area")
            click("View and region match")
            click("Review evidence")
            visible("Save with no finding") // Only available after a successful inference window.
            enter(note)
            click("Save manual observation")
            visible("Operator · MANUAL")
            visible("Visit history")
            scenario.recreate()
            click(checkpoint)
            visible("Visits · 1")
            until("saved visit") { tree ->
                tree.filterIsInstance<Button>().firstOrNull { it.text.endsWith("MANUAL") }?.performClick() == true
            }
            visible(note)
            visible("Visit history")
            scenario.onActivity { activity ->
                val images = views(activity.window.decorView).filterIsInstance<FrameView>()
                assertEquals(2, images.size)
                assertTrue(images.all { it.image != null && it.polygon.size == 4 })
            }
        }
    }
}
