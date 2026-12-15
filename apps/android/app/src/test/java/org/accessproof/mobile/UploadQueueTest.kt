package org.accessproof.mobile

import android.content.Context
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class UploadQueueTest {
    @Test fun failureSurvivesRestartAndAccountChangesCannotTransfer() {
        val context: Context = RuntimeEnvironment.getApplication()
        val target = Destination("https://test.invalid", "org", "account")
        UploadQueue(context).use { q ->
            assertThrows(IllegalStateException::class.java) {
                q.transfer("visit", target, {}) { error("offline") }
            }
            assertEquals("Failed", q.find("visit")!!.state)
        }
        UploadQueue(context).use { q ->
            var writes = 0
            for (other in listOf(target.copy(user = "other"), target.copy(workspace = "other"),
                target.copy(project = "other"))) {
                assertThrows(IllegalStateException::class.java) {
                    q.transfer("visit", other, {}) { writes++ }
                }
            }
            assertEquals(0, writes)
            repeat(2) { q.transfer("visit", target, {}) { writes++ } }
            assertEquals(1, writes)
            assertEquals("Synchronised", q.find("visit")!!.state)
        }
    }
}
