package org.accessproof.mobile

import kotlin.math.abs

const val MODEL = "mediapipe-efficientdet-lite0-int8-v1/litert-1.4.2-cpu"
const val CONFIG = "guided-v1"
const val WINDOW = 5
const val CONFIDENCE = .35f

enum class Evidence(val message: String) {
    CANDIDATE("Potential obstruction candidate · review required"),
    NONE("No supported object detected · review required"),
    INSUFFICIENT("Insufficient evidence · capture again")
}

data class Hit(val label: String, val score: Float, val box: Box)
data class Track(val hit: Hit, val hits: Int, val firstNs: Long, val lastNs: Long)

class Grouper {
    private val tracks = mutableListOf<Track>()
    private var timestamp: Long? = null

    fun reset() {
        tracks.clear()
        timestamp = null
    }

    // A track can be matched once per frame, including for adjacent chairs.
    fun add(hits: List<Hit>, time: Long): List<Int> {
        require(timestamp == null || time > timestamp!!)
        timestamp = time
        val available = tracks.indices.toMutableSet()
        return hits.sortedByDescending { it.score }.map { hit ->
            val id = available.filter { tracks[it].hit.label == hit.label }
                .maxByOrNull { tracks[it].hit.box.iou(hit.box) }
                ?.takeIf { tracks[it].hit.box.iou(hit.box) >= 0.35f }
            if (id == null) {
                tracks += Track(hit, 1, time, time)
                tracks.lastIndex
            } else {
                available.remove(id)
                val previous = tracks[id]
                tracks[id] = Track(hit, previous.hits + 1, previous.firstNs, time)
                id
            }
        }
    }

    // Exact box and score of the saved image, metadata from the full window.
    fun describe(hits: List<Hit>, ids: List<Int>) =
        hits.sortedByDescending { it.score }.zip(ids) { hit, id -> tracks[id].copy(hit = hit) }
}

data class Quality(val mean: Double, val variance: Double, val movement: Double, val gyro: Float?) {
    val problem get() = when {
        mean < 42 -> "Too dark. Add light or change position."
        mean > 218 -> "Too bright. Avoid glare or direct sun."
        movement > 17 || (gyro ?: 0f) > .32f -> "Movement. Realign with the outline and hold still."
        variance < 54 -> "Too soft. Clean the lens and wait for focus."
        else -> null
    }
}

const val SAMPLE = 128

class QualityMeter {
    private var previous: IntArray? = null
    private var anchor: IntArray? = null
    fun anchorHere(enable: Boolean) { anchor = if (enable) previous else null }

    private fun difference(a: IntArray, b: IntArray?) = if (b == null) 0.0
        else a.indices.sumOf { abs(a[it] - b[it]) }.toDouble() / a.size

    fun measure(rgb: IntArray, gyro: Float?): Quality {
        val y = IntArray(rgb.size) { i ->
            val v = rgb[i]
            (77 * ((v shr 16) and 255) + 150 * ((v shr 8) and 255) + 29 * (v and 255)) shr 8
        }
        var sum = 0.0
        var squares = 0.0
        for (r in 1 until SAMPLE - 1) for (c in 1 until SAMPLE - 1) {
            val i = r * SAMPLE + c
            val lap = 4 * y[i] - y[i - 1] - y[i + 1] - y[i - SAMPLE] - y[i + SAMPLE]
            sum += lap
            squares += lap * lap
        }
        val n = (SAMPLE - 2.0) * (SAMPLE - 2.0)
        val delta = maxOf(difference(y, previous), difference(y, anchor))
        previous = y
        return Quality(y.average(), squares / n - (sum / n) * (sum / n), delta, gyro)
    }
}

fun classify(enabled: Boolean, count: Int, candidates: List<Track>) = when {
    !enabled || count < WINDOW -> Evidence.INSUFFICIENT
    candidates.isEmpty() -> Evidence.NONE
    else -> Evidence.CANDIDATE
}
