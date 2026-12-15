package org.accessproof.mobile

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.*
import android.view.MotionEvent
import android.view.View
import android.widget.TextView

class FrameView(context: Context) : View(context) {
    private val density = resources.displayMetrics.density
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    var image: Bitmap? = null
        set(value) { field = value; invalidate() }
    var ghost: Bitmap? = null
        set(value) { field = value; invalidate() }
    var polygon = emptyList<Point>()
        set(value) { field = value; invalidate() }
    var tracks = emptyList<Track>()
    var onVertex: ((Point) -> Unit)? = null
    var metrics: Metrics? = null
    var timestamp = 0L
    private var previous = -1L

    init {
        setBackgroundColor(0xff122b31.toInt())
        clipToOutline = true
    }

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        val bitmap = image ?: return false
        val add = onVertex ?: return false
        if (event.action == MotionEvent.ACTION_UP) {
            val point = Fit(bitmap.width, bitmap.height, width, height).toImage(Point(event.x, event.y))
            if (point != null) add(point)
        }
        return true
    }

    override fun onDraw(canvas: Canvas) {
        val bitmap = image ?: return
        val fit = Fit(bitmap.width, bitmap.height, width, height)
        val dest = RectF(fit.x, fit.y, fit.x + fit.w, fit.y + fit.h)
        paint.style = Paint.Style.FILL
        paint.alpha = 255
        canvas.drawBitmap(bitmap, null, dest, paint)
        ghost?.let {
            paint.alpha = 80
            canvas.drawBitmap(it, null, dest, paint)
            paint.alpha = 255
        }
        val vertices = polygon.map(fit::toView)
        if (vertices.isNotEmpty()) {
            val path = Path()
            path.moveTo(vertices.first().x, vertices.first().y)
            vertices.drop(1).forEach { path.lineTo(it.x, it.y) }
            if (vertices.size >= 3) path.close()
            paint.color = 0x3326ffda
            canvas.drawPath(path, paint)
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = 2.5f * density
            paint.color = 0xff62ffe5.toInt()
            canvas.drawPath(path, paint)
            paint.style = Paint.Style.FILL
            for (p in vertices) canvas.drawCircle(p.x, p.y, 4 * density, paint)
        }
        for ((i, track) in tracks.withIndex()) {
            val box = track.hit.box
            val a = fit.toView(Point(box.left, box.top))
            val b = fit.toView(Point(box.right, box.bottom))
            paint.color = 0xffffcd50.toInt()
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = 3 * density
            canvas.drawRect(a.x, a.y, b.x, b.y, paint)
            paint.style = Paint.Style.FILL
            paint.textSize = 14 * density
            val label = "${i + 1} · ${track.hit.label}"
            val textWidth = paint.measureText(label) + 8 * density
            val x = minOf(a.x, width - textWidth)
            val y = minOf(a.y, height - 22 * density)
            canvas.drawRect(x, y, x + textWidth, y + 22 * density, paint)
            paint.color = Color.BLACK
            canvas.drawText(label, x + 4 * density, y + 16 * density, paint)
        }
        if (timestamp != previous) {
            previous = timestamp
            metrics?.event("preview", timestamp)
        }
    }
}

@SuppressLint("AppCompatCustomView")
class Feedback(context: Context) : TextView(context) {
    private var pending: (() -> Unit)? = null
    fun update(metrics: Metrics, timestamp: Long, kind: String, copy: String) {
        text = copy
        pending = { metrics.feedback(this, timestamp, kind) }
        invalidate()
    }
    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        pending?.invoke()
        pending = null
    }
}
