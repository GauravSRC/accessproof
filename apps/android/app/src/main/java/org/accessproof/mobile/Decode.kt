package org.accessproof.mobile

import java.nio.FloatBuffer
import kotlin.math.exp
import kotlin.math.pow
import kotlin.math.sqrt

const val ANCHORS = 19206
const val CLASSES = 90

// The pinned artifact emits raw heads. Its V001 metadata supplies unit-scale
// YXHW offsets, exponential dimensions, probabilities and fixed anchors.
// Reconstruct the regular grids instead of reading a second schema on-device.
object Decode {
    private val labels = mapOf(1 to "bicycle", 61 to "chair")

    fun bounds(index: Int, y: Float, x: Float, dh: Float, dw: Float): Box {
        var cell = index / 9
        val grid = intArrayOf(40, 20, 10, 5, 3).first {
            if (cell < it * it) true else { cell -= it * it; false }
        }
        val base = 3f / grid * 2f.pow((index % 9 / 3) / 3f)
        val ratio = sqrt(floatArrayOf(1f, 2f, .5f)[index % 3])
        val height = base / ratio
        val width = base * ratio
        val cy = (cell / grid + .5f) / grid + y * height
        val cx = (cell % grid + .5f) / grid + x * width
        val ry = .5f * height * exp(dh)
        val rx = .5f * width * exp(dw)
        return detectorBox(floatArrayOf(cy - ry, cx - rx, cy + ry, cx + rx))
    }

    fun detect(scores: FloatBuffer, boxes: FloatBuffer): List<Hit> {
        val raw = mutableListOf<Hit>()
        for ((slot, label) in labels) {
            for (i in 0 until ANCHORS) {
                val score = scores[i * CLASSES + slot]
                if (score < CONFIDENCE) continue
                val p = i * 4
                val box = bounds(i, boxes[p], boxes[p+1], boxes[p+2], boxes[p+3])
                if (box.area > 0) raw += Hit(label, score, box)
            }
        }
        val kept = mutableListOf<Hit>()
        for (hit in raw.sortedByDescending { it.score }) {
            if (kept.none { it.label == hit.label && it.box.iou(hit.box) > .45f }) kept += hit
            if (kept.size == 20) break
        }
        return kept
    }
}
