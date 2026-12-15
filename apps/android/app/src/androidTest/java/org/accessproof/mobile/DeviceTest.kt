package org.accessproof.mobile

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Color
import android.widget.TextView
import androidx.room.Room
import androidx.test.core.app.ActivityScenario
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import java.io.File
import java.util.UUID
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class DeviceTest {
    private val context: Context get() = ApplicationProvider.getApplicationContext()

    @Test fun launchWithoutPermissionOrCloud() {
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            scenario.onActivity {
                val found = arrayListOf<android.view.View>()
                it.window.decorView.findViewsWithText(found, "Checkpoints", android.view.View.FIND_VIEWS_WITH_TEXT)
                assertTrue(found.any { v -> v is TextView && v.text.toString() == "Checkpoints" })
            }
        }
    }

    @Test fun nativeModelLoadsAndRunsOnSyntheticGrayFrame() {
        val image = Bitmap.createBitmap(480, 640, Bitmap.Config.ARGB_8888)
        image.eraseColor(Color.GRAY)
        Detector(context).use { assertTrue(it.detect(image).isEmpty()) }
    }

    @Test fun rotatesPixelsBeforeModelAndRegionTransforms() {
        val bitmap = Bitmap.createBitmap(4, 2, Bitmap.Config.ARGB_8888)
        bitmap.setPixel(0, 0, Color.RED)
        val upright = upright(bitmap, 90)
        assertEquals(2, upright.width)
        assertEquals(4, upright.height)
        assertEquals(Color.RED, upright.getPixel(1, 0))
        assertEquals(Color.RED, upright(bitmap, 270).getPixel(0, 3))
    }

    @Test fun localHistorySurvivesReopenAndRecoversInterruptedWrites() = runBlocking {
        val key = "device-test-" + UUID.randomUUID()
        val folder = File(context.cacheDir, key).apply { mkdirs() }
        suspend fun <T> withDb(block: suspend (ProofDb) -> T): T {
            val db = Room.databaseBuilder(context, ProofDb::class.java, key).build()
            return try { block(db) } finally { db.close() }
        }
        val bitmap = Bitmap.createBitmap(320, 240, Bitmap.Config.ARGB_8888)
        bitmap.eraseColor(Color.GRAY)
        val photo = Photo(bitmap, 123L, 42L, Quality(127.0, 70.0, 0.0, null))
        val polygon = listOf(Point(.1f,.1f), Point(.9f,.1f), Point(.5f,.8f))
        try {
            val cp = withDb { db ->
                val storage = Storage(folder, db)
                val registered = storage.register("Synthetic", photo, polygon)
                val manual = Observation(photo, Evidence.INSUFFICIENT, emptyList(), 0L)
                storage.save(registered, manual, "MANUAL", "Synthetic sign")
                val invalid = runCatching { storage.save(registered, manual, "NO_FINDING", "") }
                assertTrue(invalid.isFailure)
                registered
            }
            val partial = File(folder, "evidence/${UUID.randomUUID()}.part")
            partial.writeText("partial")
            withDb { db ->
                val store = Storage(folder, db)
                assertEquals(0, store.recover())
                assertFalse(partial.exists())
                assertEquals(2, File(folder,"evidence").listFiles()!!.size)
                assertEquals(cp, db.records().checkpoints().single())
                assertEquals(polygon, cp.points())
                val visit = db.records().history(cp.id).single()
                assertEquals("Synthetic sign", visit.notes)
                assertEquals("INSUFFICIENT", visit.state)
                assertEquals(320, store.read(visit.evidence)!!.width)
                assertTrue(File(folder, visit.evidence).delete())
                assertEquals(1, store.recover())
                assertNull(store.read(visit.evidence))
                assertEquals(visit, db.records().history(cp.id).single())
            }
        } finally {
            context.deleteDatabase(key)
            folder.deleteRecursively()
        }
    }
}
