package org.accessproof.mobile

import android.app.Activity
import android.app.AlertDialog
import android.text.InputType
import android.view.View
import android.view.WindowManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import java.util.UUID
import java.util.concurrent.Executors

/** User-initiated outbox. A single executor serializes all queue mutations in this process. */
object SyncDialog {
    private val executor = Executors.newSingleThreadExecutor()

    fun show(activity: Activity, visit: Visit, cp: Checkpoint) {
        val base = BuildConfig.SUPABASE_URL
        val key = BuildConfig.SUPABASE_PUBLISHABLE_KEY
        if (base.isBlank() || key.isBlank()) {
            AlertDialog.Builder(activity).setTitle("Local only")
                .setMessage("Team sync is optional. This build has no Supabase workspace configured.")
                .setPositiveButton("Close", null).show()
            return
        }
        val context = activity.applicationContext
        val panel = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(40, 16, 40, 16)
        }
        fun field(label: String, type: Int) = EditText(activity).apply {
            hint = label
            contentDescription = label
            inputType = InputType.TYPE_CLASS_TEXT or type
            importantForAutofill = View.IMPORTANT_FOR_AUTOFILL_NO
            isSaveEnabled = false
            panel.addView(this)
        }
        val status = TextView(activity).apply {
            text = "Checking outbox…"
            accessibilityLiveRegion = View.ACCESSIBILITY_LIVE_REGION_POLITE
            panel.addView(this)
        }
        val workspace = field("Workspace UUID", InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS)
        val email = field("Account email", InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS)
        val password = field("Password", InputType.TYPE_TEXT_VARIATION_PASSWORD)
        panel.addView(TextView(activity).apply {
            text = "Send both photos, inspection area, findings and notes for ${cp.name} to members of this workspace on $base. This visit will stay linked to that account and workspace. Only share authorised evidence."
        })
        val dialog = AlertDialog.Builder(activity).setTitle("Share reviewed visit")
            .setView(ScrollView(activity).apply { addView(panel) })
            .setPositiveButton("Link and upload", null)
            .setNegativeButton("Close", null).show()
        dialog.window?.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        val send = dialog.getButton(AlertDialog.BUTTON_POSITIVE)
        send.isEnabled = false
        fun ui(block: () -> Unit) = activity.runOnUiThread {
            if (!activity.isDestroyed && !activity.isFinishing && dialog.isShowing) block()
        }
        executor.execute {
            try {
                val job = UploadQueue(context).use { it.find(visit.id) }
                ui {
                    val done = job?.state == "Synchronised"
                    status.text = when (job?.state) {
                        null -> "Saved locally. Sign in to share."
                        "Uploading" -> "Interrupted. Sign in again to retry."
                        else -> job.state
                    }
                    if (job != null) {
                        workspace.setText(job.destination.workspace)
                        workspace.isEnabled = false
                        send.text = "Retry"
                    }
                    send.isEnabled = !done
                    if (done) {
                        email.visibility = View.GONE
                        password.visibility = View.GONE
                        send.visibility = View.GONE
                    }
                }
            } catch (_: Exception) {
                ui { status.text = "Cannot read outbox. Check device storage." }
            }
        }
        send.setOnClickListener {
            val org = runCatching { UUID.fromString(workspace.text.toString().trim()).toString() }.getOrNull()
            val account = email.text.toString().trim()
            val secret = password.text.toString()
            if (org == null || account.isEmpty() || secret.isEmpty()) {
                status.text = "Enter a workspace UUID, email and password."
                return@setOnClickListener
            }
            password.text.clear()
            send.isEnabled = false
            workspace.isEnabled = false
            status.text = "Verifying access…"
            executor.execute {
                val api = SyncApi(base, key)
                try {
                    val target = api.signIn(account, secret, org)
                    UploadQueue(context).use { queue ->
                        if (queue.find(visit.id)?.let { it.destination != target } == true)
                            throw SyncFailure("Use the account and project originally linked to this visit.")
                        queue.transfer(visit.id, target, { value -> ui { status.text = value } }) {
                            api.upload(context.filesDir, target, visit, cp)
                        }
                    }
                    ui { send.visibility = View.GONE }
                } catch (e: Exception) {
                    ui {
                        status.text = if (e is SyncFailure) e.message else "Failed. Check network, storage and record. Reopen to retry."
                        send.text = "Retry"
                        send.isEnabled = true
                    }
                } finally {
                    api.close()
                }
            }
        }
    }
}
