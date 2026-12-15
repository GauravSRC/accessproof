package org.accessproof.mobile

import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min

data class Point(val x: Float, val y: Float) {
    fun inImage() = x in 0f..1f && y in 0f..1f
}

data class Box(val left: Float, val top: Float, val right: Float, val bottom: Float) {
    val area get() = max(0f, right - left) * max(0f, bottom - top)

    fun iou(other: Box): Float {
        val overlap = Box(max(left, other.left), max(top, other.top),
            min(right, other.right), min(bottom, other.bottom)).area
        return if (overlap == 0f) 0f else overlap / (area + other.area - overlap)
    }
}

// Camera pixels become upright before any other transform. Model input is a
// full-frame resize. SSD postprocessing emits normalized [y0,x0,y1,x1].
fun detectorBox(bounds: FloatArray): Box {
    fun edge(i: Int) = bounds[i].coerceIn(0f, 1f)
    return Box(edge(1), edge(0), edge(3), edge(2))
}

class Fit(imageWidth: Int, imageHeight: Int, width: Int, height: Int) {
    private val scale = min(width.toFloat() / imageWidth, height.toFloat() / imageHeight)
    val w = imageWidth * scale
    val h = imageHeight * scale
    val x = (width - w) / 2f
    val y = (height - h) / 2f

    fun toView(p: Point) = Point(x + w * p.x, y + h * p.y)
    fun toImage(p: Point) = Point((p.x - x) / w, (p.y - y) / h).takeIf { it.inImage() }
}

private fun cross(a: Point, b: Point, c: Point): Float =
    (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

// Strictly convex regions keep the editing rule and overlap test predictable.
fun validPolygon(vertices: List<Point>): Boolean {
    if (vertices.size !in 3..10 || !vertices.all { it.inImage() }) return false
    var area2 = 0f
    val side = cross(vertices[0], vertices[1], vertices[2]) > 0
    for ((i, a) in vertices.withIndex()) {
        val b = vertices[(i + 1) % vertices.size]
        area2 += a.x * b.y - a.y * b.x
        for (v in vertices) {
            if (v === a || v === b) continue
            val c = cross(a, b, v)
            if (abs(c) < 0.0001f || (c > 0) != side) return false
        }
    }
    return abs(area2) >= 0.04f && vertices.distinct().size == vertices.size
}

// Separating-axis test. A sliver of overlap is a prompt for human review.
fun overlaps(polygon: List<Point>, box: Box): Boolean {
    if (box.area <= 0 || polygon.maxOf { it.x } <= box.left || polygon.minOf { it.x } >= box.right ||
        polygon.maxOf { it.y } <= box.top || polygon.minOf { it.y } >= box.bottom) return false
    val corners = listOf(Point(box.left, box.top), Point(box.right, box.top),
        Point(box.left, box.bottom), Point(box.right, box.bottom))
    val positive = cross(polygon[0], polygon[1], polygon[2]) > 0
    for ((i, a) in polygon.withIndex()) {
        val b = polygon[(i + 1) % polygon.size]
        if (corners.all { if (positive) cross(a, b, it) <= 0 else cross(a, b, it) >= 0 }) return false
    }
    return true
}
