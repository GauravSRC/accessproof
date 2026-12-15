package org.accessproof.mobile

import android.Manifest
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.SystemClock
import android.text.InputFilter
import android.view.View
import android.view.ViewGroup
import android.widget.*
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.lifecycle.lifecycleScope
import java.text.DateFormat
import java.util.Date
import kotlinx.coroutines.*

private const val GREEN = 0xff00665a.toInt()
private const val INK = 0xff122b31.toInt()
private const val MUTED = 0xff40585d.toInt()
private const val PALE = 0xffd9eee9.toInt()
private const val WARNING = 0xff914800.toInt()

class MainActivity : ComponentActivity() {
    private val db by lazy { ProofDb.get(this) }
    private val storage by lazy { Storage(filesDir, db) }
    private lateinit var body: LinearLayout
    private var camera: Camera? = null
    private var scan: Scan? = null
    private var resumeCamera: (() -> Unit)? = null
    private var goBack: (() -> Unit)? = null
    private var afterPermission: (() -> Unit)? = null
    private var epoch = 0
    private var writing = false

    private val permission = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val continuation = afterPermission
        afterPermission = null
        if (granted) continuation?.invoke()
        else toast("Camera access needed. Enable it in Settings → Apps → AccessProof → Permissions.")
    }

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        WindowCompat.setDecorFitsSystemWindows(window, false)
        window.addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE)
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (!writing) goBack?.invoke() ?: finish()
            }
        })
        home()
    }

    private fun stopCamera() {
        scan?.close()
        scan = null
        camera?.close()
        camera = null
    }

    override fun onStart() {
        super.onStart()
        if (camera == null) resumeCamera?.invoke()
    }

    override fun onStop() {
        stopCamera()
        super.onStop()
    }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        if (camera != null) resumeCamera?.invoke()
    }

    private fun dp(value: Int) = (resources.displayMetrics.density * value).toInt()
    private fun toast(copy: String) = Toast.makeText(this, copy, Toast.LENGTH_LONG).show()
    private fun date(time: Long) = DateFormat.getDateTimeInstance().format(Date(time))
    private fun rounded(color: Int) = GradientDrawable().apply {
        setColor(color)
        cornerRadius = dp(14).toFloat()
    }

    private fun <T : View> add(item: T, height: Int = ViewGroup.LayoutParams.WRAP_CONTENT): T {
        body.addView(item, LinearLayout.LayoutParams(-1, height).apply { bottomMargin = dp(12) })
        return item
    }

    private fun label(copy: String, size: Float = 16f, color: Int = MUTED, bold: Boolean = false) =
        add(TextView(this).apply {
            text = copy
            textSize = size
            setTextColor(color)
            if (bold) setTypeface(typeface, Typeface.BOLD)
            setLineSpacing(dp(2).toFloat(), 1f)
        })

    private fun button(copy: String, primary: Boolean = false, action: () -> Unit) =
        add(Button(this).apply {
            text = copy
            textSize = 16f
            isAllCaps = false
            minHeight = dp(52)
            setPadding(dp(14), dp(12), dp(14), dp(12))
            setTextColor(if (primary) Color.WHITE else INK)
            background = android.graphics.drawable.RippleDrawable(
                android.content.res.ColorStateList.valueOf(0x4490e8cf),
                rounded(if (primary) GREEN else PALE), null)
            setOnClickListener { if (!writing) action() }
        })

    private fun input(copy: String, limit: Int) = add(EditText(this).apply {
        hint = copy
        minHeight = dp(56)
        filters = arrayOf(InputFilter.LengthFilter(limit))
        setTextColor(INK)
        setHintTextColor(MUTED)
        setPadding(dp(14), dp(12), dp(14), dp(12))
        background = rounded(Color.WHITE)
        setSingleLine(limit == 200)
    })

    private fun page(step: String, title: String, back: (() -> Unit)? = null) {
        epoch++
        stopCamera()
        resumeCamera = null
        afterPermission = null
        goBack = back
        body = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(20), dp(20), dp(24))
        }
        val scroll = ScrollView(this).apply {
            isFillViewport = true
            addView(body)
        }
        ViewCompat.setOnApplyWindowInsetsListener(scroll) { view, insets ->
            val padding = insets.getInsets(WindowInsetsCompat.Type.systemBars() or
                WindowInsetsCompat.Type.displayCutout() or WindowInsetsCompat.Type.ime())
            view.setPadding(padding.left, padding.top, padding.right, padding.bottom)
            insets
        }
        setContentView(scroll)
        label("ACCESSPROOF     /     $step", 13f, GREEN, true).letterSpacing = .08f
        label(title, 27f, INK, true)
    }

    private fun imagePanel(description: String, bitmap: Bitmap?, area: List<Point>, boxes: List<Track> = emptyList()) =
        add(FrameView(this).apply {
            image = bitmap
            contentDescription = description
            polygon = area
            tracks = boxes
        }, (resources.displayMetrics.heightPixels * .43f).toInt().coerceIn(dp(205), dp(440)))

    private fun <T> io(save: Boolean = false, operation: suspend () -> T, show: (T) -> Unit) {
        if (writing) return
        writing = save
        val ticket = epoch
        lifecycleScope.launch {
            val result = try {
                withContext(Dispatchers.IO) { operation() }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                if (ticket == epoch) toast(if (save) "Save failed. Check storage and retry. ${e.message.orEmpty().take(80)}"
                    else "Cannot read records. Check free space and restart.")
                return@launch
            } finally {
                if (save) writing = false
            }
            if (ticket == epoch) show(result)
        }
    }

    private fun home() {
        page("OFFLINE", "Checkpoints")
        label("Compare visits to an entrance, ramp or passage. Keep faces and personal details out of the frame.")
        button("＋  Register checkpoint", true) { register() }
        io(operation = { storage.recover() to db.records().checkpoints() }) { (missing, checkpoints) ->
            if (missing > 0) label("$missing evidence files missing. Affected records are incomplete.", color = WARNING)
            if (checkpoints.isEmpty()) label("Start with one reference view. Mark the area you will inspect again.")
            for (cp in checkpoints) button(cp.name + "\n" + date(cp.created)) { history(cp) }
            label("This tool cannot certify access, measure clearance, identify every hazard or guide navigation. A person must review each visit.", 14f)
        }
    }

    private fun register() {
        page("01    REFERENCE", "Name a checkpoint", ::home)
        val name = input("e.g. Library east ramp", 200)
        label("Choose a place where you can repeat the same view. Use a short, non-personal name.")
        button("Open camera", true) {
            val title = name.text.toString().trim()
            if (title.isBlank()) name.error = "Enter a name" else capture(title)
        }
        button("Cancel", action = ::home)
    }

    private fun polygon(name: String, photo: Photo) {
        val retake = { capture(name) }
        page("02    REGION", "Mark inspection area", retake)
        label("Tap 3–10 corners in order around the area. Keep the shape convex with no crossing edges.")
        val panel = imagePanel("Reference. Tap corners in sequence.", photo.image, emptyList())
        val count = label("No corners marked", color = INK)
        fun update(points: List<Point>) {
            panel.polygon = points
            count.text = "${points.size} corners · " + if (validPolygon(points)) "ready to save" else "check area or add corners"
        }
        panel.onVertex = { if (!writing && panel.polygon.size < 10) update(panel.polygon + it) }
        button("Undo last corner") { update(panel.polygon.dropLast(1)) }
        button("Save checkpoint", true) {
            val vertices = panel.polygon
            if (!validPolygon(vertices)) toast("Trace a convex area covering at least 2% of the frame.")
            else io(true, { storage.register(name, photo, vertices) }) { history(it) }
        }
        button("Retake", action = retake)
        button("Cancel", action = ::home)
    }

    private fun history(cp: Checkpoint) {
        page("HISTORY", cp.name, ::home)
        label("Reference · ${date(cp.created)}", 15f, INK)
        io(operation = { storage.read(cp.reference) to db.records().history(cp.id) }) { (ref, visits) ->
            if (ref == null) label("Missing reference. Register a new checkpoint to resume.", color = WARNING)
            else {
                imagePanel("Reference with inspection area", ref, cp.points())
                button("Inspect again", true) { capture(cp.name, cp, ref) }
            }
            button("All checkpoints", action = ::home)
            label("Visits · ${visits.size}", 21f, INK, true)
            for (visit in visits) button("${date(visit.captured)}\n${visit.decision.replace('_', ' ')}") { detail(cp, visit) }
        }
    }

    private fun detail(cp: Checkpoint, visit: Visit) {
        page("REVIEWED VISIT", cp.name) { history(cp) }
        label("Operator · ${visit.decision.replace('_', ' ')}", 18f, GREEN, true)
        if (visit.notes.isNotBlank()) label(visit.notes, color = INK)
        label("Automatic state at capture\n${Evidence.valueOf(visit.state).message}")
        io(operation = { storage.read(cp.reference) to storage.read(visit.evidence) }) { (before, after) ->
            if (before == null || after == null) label("Incomplete record. Evidence missing or unreadable.", color = WARNING)
            if (before != null) {
                label("Reference · ${date(cp.created)}")
                imagePanel("Reference", before, cp.points())
            }
            if (after != null) {
                label("Visit · ${date(visit.captured)}")
                imagePanel("Reviewed evidence", after, cp.points(), visit.tracks())
                describe(visit.tracks())
            }
            label("${visit.model} · ${visit.config}", 13f)
            button("Visit history", true) { history(cp) }
            if (before != null && after != null) button("Team review · optional") {
                SyncDialog.show(this, visit, cp)
            }
        }
    }

    private fun describe(tracks: List<Track>) {
        tracks.forEachIndexed { i, track ->
            val score = (track.hit.score * 100).toInt()
            label("${i + 1} · ${track.hit.label} · model score $score% · ${track.hits}/$WINDOW frames", 15f, INK)
        }
    }

    private fun review(cp: Checkpoint, ref: Bitmap, result: Observation) {
        val retake = { capture(cp.name, cp, ref) }
        page("04    REVIEW", cp.name) { history(cp) }
        label(result.state.message, 19f, INK, true)
        imagePanel("Visit with inspection region and automatic candidates", result.photo.image, cp.points(), result.tracks)
        describe(result.tracks)
        label("The detector covers chairs and bicycles only. Overlap suggests a review, not physical blockage. No detection does not establish access.", 15f)
        button("Retake", action = retake)
        val notes = input("Describe an observation or correction", 4000)
        fun save(decision: String) {
            val comment = notes.text.toString().trim()
            if (decision in listOf("MANUAL", "CORRECT") && comment.isBlank()) {
                notes.error = "Describe what you observed"
                return
            }
            io(true, { storage.save(cp, result, decision, comment) }) { detail(cp, it) }
        }
        if (result.state == Evidence.CANDIDATE) {
            button("Confirm findings and save", true) { save("CONFIRM") }
            button("Save corrected findings") { save("CORRECT") }
        }
        if (result.state != Evidence.INSUFFICIENT) button("Save with no finding") { save("NO_FINDING") }
        button("Save manual observation", result.state == Evidence.INSUFFICIENT) { save("MANUAL") }
        button("Discard visit") { history(cp) }
    }

    private fun capture(name: String, cp: Checkpoint? = null, ref: Bitmap? = null) {
        val restart = { capture(name, cp, ref) }
        if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            afterPermission = restart
            permission.launch(Manifest.permission.CAMERA)
            return
        }
        val exit = { if (cp == null) register() else history(cp) }
        page(if (cp == null) "01    REFERENCE" else "03    ALIGN", name, exit)
        resumeCamera = restart
        val area = cp?.points().orEmpty()
        val panel = imagePanel("Live view with inspection region", null, area)
        val hint = add(Feedback(this).apply {
            text = "Waiting for the camera…"
            setTextColor(INK)
            textSize = 16f
            minHeight = dp(46)
        })
        var current: Photo? = null
        var arrived = 0L
        var completed: Observation? = null
        var stable = 0
        var lastProblem: String? = null
        var detectorError = false
        fun suitable(): Photo? {
            val frame = current
            if (frame == null || SystemClock.elapsedRealtime() - arrived > 700 || stable < 2) {
                toast("Wait for two suitable frames and check the region.")
                return null
            }
            return frame
        }
        val action = button(if (cp == null) "Capture reference" else "View and region match · scan", true) {
            val result = completed
            if (result != null && cp != null && ref != null) {
                review(cp, ref, result)
            } else if (scan?.running != true) {
                val photo = suitable() ?: return@button
                if (cp == null) polygon(name, photo)
                else {
                    detectorError = false
                    camera?.metrics?.event("begin", photo.frameNs)
                    scan?.begin()
                    hint.text = "Hold still while five suitable frames are analysed."
                }
            }
        }
        if (cp != null && ref != null) {
            label("Match the translucent reference. Check that the outlined region still covers the same area.", 15f)
            button("Show or hide reference") {
                if (completed == null) panel.ghost = if (panel.ghost == null) ref else null
            }
            button("Region matches · record manually") {
                if (completed != null) return@button
                val frame = suitable() ?: return@button
                review(cp, ref, Observation(frame, Evidence.INSUFFICIENT, emptyList(), 0L))
            }
        }
        button("Restart capture", action = restart)
        button("Cancel", action = exit)
        val stream = Camera(this, receive = { photo ->
            if (completed != null) return@Camera
            val alignedSize = ref == null || ref.width * photo.image.height == ref.height * photo.image.width
            if (current == null && alignedSize) panel.ghost = ref
            arrived = SystemClock.elapsedRealtime()
            current = photo
            panel.timestamp = photo.frameNs
            panel.image = photo.image
            val issue = if (alignedSize) photo.quality.problem else "Rotate the phone to match the reference orientation."
            if (issue != null) {
                stable = 0
                if (scan?.running == true) scan?.interrupt()
                if (!alignedSize) {
                    panel.ghost = null
                    panel.polygon = emptyList()
                }
                if (issue != lastProblem) {
                    hint.setTextColor(WARNING)
                    hint.update(camera!!.metrics, photo.frameNs, "retake", "Insufficient evidence · capture again. $issue")
                }
                lastProblem = issue
            } else {
                stable++
                lastProblem = null
                if (stable == 2 && !detectorError) {
                    hint.setTextColor(GREEN)
                    val guide = if (cp == null) "Hold still and check framing." else "Confirm the reference and area before scanning."
                    hint.update(camera!!.metrics, photo.frameNs, "quality", guide)
                }
                scan?.consider(photo)
            }
        }, failure = {
            stopCamera()
            stable = 0
            hint.setTextColor(WARNING)
            hint.text = it
        })
        camera = stream
        panel.metrics = stream.metrics
        if (cp != null) scan = Scan(this, stream, area, message = { photo, copy, kind ->
            detectorError = kind == "retake"
            hint.setTextColor(if (detectorError) WARNING else INK)
            hint.update(stream.metrics, photo.frameNs, kind, copy)
        }, finished = { result, lastNs ->
            stream.metrics.event("window", lastNs, org.json.JSONObject().put("spanNs", result.spanNs))
            completed = result
            panel.metrics = null
            panel.ghost = null
            panel.tracks = result.tracks
            panel.image = result.photo.image
            hint.update(stream.metrics, lastNs, "complete", result.state.message)
            action.text = "Review evidence"
            resumeCamera = null
            stopCamera()
        })
        stream.start()
    }
}
