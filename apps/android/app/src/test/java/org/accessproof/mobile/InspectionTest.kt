package org.accessproof.mobile

import java.nio.FloatBuffer
import org.junit.Assert.*
import org.junit.Test

class InspectionTest {
    private val diamond = listOf(Point(.5f,0f), Point(1f,.5f), Point(.5f,1f), Point(0f,.5f))
    private val chair = Hit("chair", .9f, Box(.1f,.2f,.5f,.8f))

    @Test fun fitPreservesCoordinatesAndRejectsLetterboxing() {
        for ((w,h) in listOf(640 to 480, 480 to 640)) {
            val fit = Fit(w, h, 355, 630)
            val p = Point(.32f, .76f)
            val mapped = fit.toImage(fit.toView(p))!!
            assertEquals(p.x, mapped.x, .00001f)
            assertEquals(p.y, mapped.y, .00001f)
            assertNull(fit.toImage(Point(50f, 0f)))
        }
        val landscape = Fit(480, 640, 840, 320)
        assertEquals(300f, landscape.x, .0001f)
        assertNull(landscape.toImage(Point(240f, 100f)))
    }

    @Test fun acceptsEitherWindingAndRejectsCrossedOrTinyRegions() {
        assertTrue(validPolygon(diamond))
        assertTrue(validPolygon(diamond.reversed()))
        assertFalse(validPolygon(listOf(diamond[0], diamond[2], diamond[1], diamond[3])))
        assertFalse(validPolygon(diamond + diamond.first()))
        assertFalse(validPolygon(diamond.map { Point(it.x * .1f,it.y * .1f) }))
    }

    @Test fun overlapUsesThePolygonRatherThanItsBoundingRectangleOrCentre() {
        assertFalse(overlaps(diamond, Box(0f,0f,.12f,.12f)))
        assertTrue(overlaps(diamond, Box(0f,.15f,.20f,.31f)))
        assertTrue(overlaps(diamond.reversed(), Box(0f,0f,1f,1f)))
    }

    @Test fun rawBicycleHeadDecodesToTheOriginalFrameWithoutSwappingAxes() {
        // One anchor from a desktop LiteRT sanity run, no photograph embedded.
        val b = Decode.bounds(19008, .07650025f, -.11475038f, .05737519f, -.05737519f)
        assertEquals(.14788f, b.left, .0001f)
        assertEquals(.22818f, b.top, .0001f)
        assertEquals(.71442f, b.right, .0001f)
        assertEquals(.86362f, b.bottom, .0001f)
    }

    @Test fun nmsIsClassSpecificAndIgnoresUnsupportedCategories() {
        val scores = FloatBuffer.allocate(ANCHORS * CLASSES)
        val boxes = FloatBuffer.allocate(ANCHORS * 4)
        scores.put(0, .95f)
        scores.put(61, .71f)
        scores.put(1, .82f)
        scores.put(CLASSES * 3 + 1, .61f)
        assertEquals(listOf("bicycle", "chair"), Decode.detect(scores, boxes).map { it.label })
    }

    @Test fun associationIsOneToOneAndRetainsTheChosenFrameBox() {
        val groups = Grouper()
        val first = groups.add(listOf(chair), 10)
        val shifted = chair.copy(box = Box(.12f,.2f,.52f,.8f))
        val matches = groups.add(listOf(shifted, chair.copy(score=.55f), chair.copy(label="bicycle")), 20)
        assertEquals(3, matches.distinct().size)
        val saved = groups.describe(listOf(chair), first).single()
        assertEquals(2, saved.hits)
        assertEquals(chair, saved.hit)
        assertEquals(10L, saved.firstNs)
        assertEquals(20L, saved.lastNs)
        groups.reset()
        val next = groups.add(listOf(chair), 25)
        assertEquals(1, groups.describe(listOf(chair), next).single().hits)
    }

    @Test fun anIncompleteOrFailedScanNeverReportsNoDetection() {
        assertEquals(Evidence.INSUFFICIENT, classify(false, WINDOW, emptyList()))
        assertEquals(Evidence.INSUFFICIENT, classify(true, WINDOW - 1, emptyList()))
        assertEquals(Evidence.NONE, classify(true, WINDOW, emptyList()))
        assertEquals(Evidence.CANDIDATE, classify(true, WINDOW, listOf(Track(chair,1,1,1))))
    }

    @Test fun qualityDistinguishesExposureTextureMovementAndAccumulatedDrift() {
        val meter = QualityMeter()
        fun sample(value: Int) = IntArray(SAMPLE*SAMPLE) { i ->
            ((value + (i%2)*16).coerceIn(0,255)) * 0x010101
        }
        assertTrue(meter.measure(sample(5), null).problem!!.contains("dark"))
        assertTrue(meter.measure(sample(240), null).problem!!.contains("bright"))
        val soft = IntArray(SAMPLE*SAMPLE) { 0x909090 }
        meter.measure(soft,null)
        assertTrue(meter.measure(soft,null).problem!!.contains("soft"))
        meter.measure(sample(100),null)
        assertNull(meter.measure(sample(100),null).problem)
        assertTrue(meter.measure(sample(100),.8f).problem!!.contains("Movement"))
        meter.anchorHere(true)
        assertNull(meter.measure(sample(111),null).problem)
        assertNotNull(meter.measure(sample(122),null).problem)
        meter.anchorHere(false)
        assertNull(meter.measure(sample(122),null).problem)
    }
}
