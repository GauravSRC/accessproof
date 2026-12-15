package org.accessproof.mobile

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.system.Os
import android.system.OsConstants
import androidx.room.*
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.util.UUID
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject

@Entity
data class Checkpoint(
    @PrimaryKey val id: String,
    val name: String,
    val reference: String,
    val polygon: String,
    val created: Long
)

@Entity(
    foreignKeys = [ForeignKey(entity = Checkpoint::class, parentColumns = ["id"], childColumns = ["checkpointId"])],
    indices = [Index("checkpointId")]
)
data class Visit(
    @PrimaryKey val id: String,
    val checkpointId: String,
    val captured: Long,
    val evidence: String,
    val state: String,
    val candidates: String,
    val quality: String,
    val decision: String,
    val notes: String,
    val model: String,
    val config: String
)

@Dao
interface Records {
    @Insert fun insert(checkpoint: Checkpoint)
    @Insert fun insert(visit: Visit)
    @Query("SELECT * FROM Checkpoint ORDER BY created DESC") fun checkpoints(): List<Checkpoint>
    @Query("SELECT * FROM Visit WHERE checkpointId = :id ORDER BY captured DESC") fun history(id: String): List<Visit>
    @Query("SELECT reference FROM Checkpoint UNION SELECT evidence FROM Visit") fun paths(): List<String>
}

@Database(entities = [Checkpoint::class, Visit::class], version = 1)
abstract class ProofDb : RoomDatabase() {
    abstract fun records(): Records

    companion object {
        @Volatile private var instance: ProofDb? = null
        fun get(context: Context) = instance ?: synchronized(this) {
            instance ?: Room.databaseBuilder(context.applicationContext, ProofDb::class.java, "proof.db")
                .setJournalMode(JournalMode.TRUNCATE)
                .build().also { instance = it }
        }
    }
}

fun encodePolygon(points: List<Point>) = JSONArray(points.map { listOf(it.x, it.y) }).toString()

fun Checkpoint.points(): List<Point> {
    val data = JSONArray(polygon)
    return List(data.length()) { i ->
        val p = data.getJSONArray(i)
        Point(p.getDouble(0).toFloat(), p.getDouble(1).toFloat())
    }
}

data class Photo(val image: Bitmap, val captured: Long, val frameNs: Long, val quality: Quality)
data class Observation(val photo: Photo, val state: Evidence, val tracks: List<Track>, val spanNs: Long) {
    fun candidates() = JSONArray(tracks.map { track ->
        val hit = track.hit
        JSONObject().put("label", hit.label).put("score", hit.score.toDouble())
            .put("box", JSONArray(with(hit.box) { listOf(left, top, right, bottom) }))
            .put("hits", track.hits).put("firstNs", track.firstNs).put("lastNs", track.lastNs)
    }).toString()

    fun qualityJson() = with(photo.quality) {
        JSONObject().put("luma", mean).put("laplacianVariance", variance)
            .put("movement", movement).put("gyro", gyro?.toDouble() ?: JSONObject.NULL)
            .put("frameNs", photo.frameNs).put("spanNs", spanNs).toString()
    }
}

fun Visit.tracks(): List<Track> {
    val data = JSONArray(candidates)
    return List(data.length()) { i ->
        val row = data.getJSONObject(i)
        val box = row.getJSONArray("box")
        fun edge(index: Int) = box.getDouble(index).toFloat()
        Track(Hit(row.getString("label"), row.getDouble("score").toFloat(),
            Box(edge(0), edge(1), edge(2), edge(3))), row.getInt("hits"), row.getLong("firstNs"), row.getLong("lastNs"))
    }
}

// Serialize save and reconciliation across activity recreations. A database
// commit always comes last. An interrupted write can only leave orphan files.
class Storage(private val root: File, private val db: ProofDb) {
    private val directory = File(root, "evidence")
    private val records get() = db.records()
    private companion object { val lock = Any() }

    fun read(path: String): Bitmap? = File(root, path).takeIf { it.isFile }?.let {
        BitmapFactory.decodeFile(it.absolutePath)
    }

    suspend fun recover() = withContext(Dispatchers.IO) {
        synchronized(lock) {
            val referenced = records.paths().toSet()
            directory.listFiles()?.filter { file ->
                file.isFile && file.name.matches(Regex("[a-f0-9-]{36}[.](jpg|part)")) &&
                    "evidence/" + file.name !in referenced
            }?.forEach { it.delete() }
            referenced.count { !File(root, it).isFile }
        }
    }

    private suspend fun <T> persist(photo: Photo, commit: (String, String) -> T) = withContext(Dispatchers.IO) {
        synchronized(lock) {
            val id = UUID.randomUUID().toString()
            val path = "evidence/$id.jpg"
            val target = File(root, path)
            val temp = File(directory, "$id.part")
            if (!directory.isDirectory && !directory.mkdir()) throw IOException("Cannot create evidence directory")
            if (directory.usableSpace < 8L * 1024 * 1024) throw IOException("Free at least 8 MiB and try again")
            try {
                FileOutputStream(temp).use { output ->
                    if (!photo.image.compress(Bitmap.CompressFormat.JPEG, 92, output)) throw IOException("JPEG failed")
                    output.fd.sync()
                }
                if (temp.length() !in 1L..6L * 1024 * 1024) throw IOException("Unsupported evidence size")
                if (!temp.renameTo(target)) throw IOException("Evidence write failed")
                val fd = Os.open(directory.path, OsConstants.O_RDONLY, 0)
                try { Os.fsync(fd) } finally { Os.close(fd) }
                commit(id, path)
            } finally {
                if (temp.exists()) temp.delete()
            }
        }
    }

    suspend fun register(name: String, photo: Photo, polygon: List<Point>) = persist(photo) { id, path ->
        require(validPolygon(polygon) && name.isNotBlank() && name.length <= 200)
        Checkpoint(id, name, path, encodePolygon(polygon), photo.captured).also { records.insert(it) }
    }

    suspend fun save(cp: Checkpoint, result: Observation, decision: String, notes: String) =
        persist(result.photo) { id, path ->
            require(notes.length <= 4000)
            require(when (decision) {
                "CONFIRM" -> result.state == Evidence.CANDIDATE
                "NO_FINDING" -> result.state != Evidence.INSUFFICIENT
                "CORRECT", "MANUAL" -> notes.isNotBlank()
                else -> false
            })
            if (read(cp.reference) == null) throw IOException("Reference missing. Register a new checkpoint.")
            Visit(id, cp.id, result.photo.captured, path, result.state.name, result.candidates(),
                result.qualityJson(), decision, notes, MODEL, CONFIG).also { records.insert(it) }
        }
}
