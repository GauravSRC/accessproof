package org.accessproof.mobile

import android.content.Context
import android.graphics.Bitmap
import org.tensorflow.lite.Interpreter
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.channels.FileChannel

private fun direct(n: Int) = ByteBuffer.allocateDirect(n).order(ByteOrder.nativeOrder())

fun Bitmap.sample(side: Int): IntArray {
    val square = Bitmap.createScaledBitmap(this, side, side, true)
    val pixels = IntArray(side * side)
    square.getPixels(pixels, 0, side, 0, 0, side, side)
    if (square !== this) square.recycle()
    return pixels
}

class Detector(context: Context) : AutoCloseable {
    private val model = context.assets.openFd("efficientdet.tflite").use { descriptor ->
        descriptor.createInputStream().channel.use {
            it.map(FileChannel.MapMode.READ_ONLY, descriptor.startOffset, descriptor.declaredLength)
        }
    }
    private val interpreter = Interpreter(model, Interpreter.Options().setNumThreads(2))
    private val input = direct(320 * 320 * 3)
    private val scores = direct(ANCHORS * CLASSES * 4)
    private val boxes = direct(ANCHORS * 4 * 4)

    init {
        interpreter.allocateTensors()
        check(interpreter.getInputTensor(0).shape().contentEquals(intArrayOf(1, 320, 320, 3)))
        check(interpreter.getOutputTensor(0).shape().contentEquals(intArrayOf(1, ANCHORS, CLASSES)))
        check(interpreter.getOutputTensor(1).shape().contentEquals(intArrayOf(1, ANCHORS, 4)))
    }

    fun detect(bitmap: Bitmap): List<Hit> {
        input.rewind()
        for (pixel in bitmap.sample(320)) {
            input.put((pixel shr 16).toByte()).put((pixel shr 8).toByte()).put(pixel.toByte())
        }
        input.rewind()
        scores.rewind()
        boxes.rewind()
        interpreter.runForMultipleInputsOutputs(arrayOf(input), mapOf(0 to scores, 1 to boxes))
        scores.rewind()
        boxes.rewind()
        return Decode.detect(scores.asFloatBuffer(), boxes.asFloatBuffer())
    }

    override fun close() = interpreter.close()
}
