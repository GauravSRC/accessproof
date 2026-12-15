package org.accessproof.mobile

import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.net.URL
import java.security.MessageDigest
import java.util.UUID
import javax.net.ssl.HttpsURLConnection

internal fun digest(bytes: ByteArray): String =
    MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

internal class SyncFailure(message: String) : Exception(message)

internal class SyncApi(private val base: String, private val key: String) {
    private var token: String? = null

    private fun request(path: String, body: ByteArray? = null, jpeg: Boolean = false): ByteArray {
        val connection = URL(base + path).openConnection() as HttpsURLConnection
        return try {
            connection.instanceFollowRedirects = false
            connection.useCaches = false
            connection.connectTimeout = 12000
            connection.readTimeout = 30000
            connection.setRequestProperty("apikey", key)
            token?.let { connection.setRequestProperty("Authorization", "Bearer $it") }
            if (body != null) {
                connection.requestMethod = "POST"
                connection.doOutput = true
                connection.setFixedLengthStreamingMode(body.size)
                connection.setRequestProperty("Content-Type", if (jpeg) "image/jpeg" else "application/json")
                connection.outputStream.use { it.write(body) }
            }
            val status = connection.responseCode
            if (status !in 200..299) {
                connection.errorStream?.close()
                val reason = when {
                    path.startsWith("/auth") -> "Sign-in failed. Check your account."
                    status == 401 || status == 403 -> "Session expired or access denied."
                    status == 409 || path.endsWith("reserve_inspection") ->
                        "Reservation rejected. Check membership, record identity and file limits."
                    else -> "Transfer failed. Check connection and retry."
                }
                throw SyncFailure("$reason (HTTP $status)")
            }
            connection.inputStream.use { it.readBytes() }
        } finally {
            connection.disconnect()
        }
    }

    fun signIn(email: String, password: String, workspace: String): Destination {
        val body = JSONObject().put("email", email).put("password", password)
        val session = JSONObject(String(request("/auth/v1/token?grant_type=password", body.toString().toByteArray())))
        token = session.getString("access_token")
        val user = UUID.fromString(session.getJSONObject("user").getString("id")).toString()
        val rows = JSONArray(String(request("/rest/v1/organizations?id=eq.$workspace&select=id")))
        if (rows.length() != 1 || rows.getJSONObject(0).getString("id") != workspace)
            throw SyncFailure("Workspace unavailable to this account.")
        return Destination(base, workspace, user)
    }

    fun close() {
        try {
            if (token != null) request("/auth/v1/logout?scope=local", byteArrayOf())
        } catch (_: Exception) {
            // No token is persisted. Server expiry still applies if logout was offline.
        } finally {
            token = null
        }
    }

    fun upload(dir: File, destination: Destination, visit: Visit, cp: Checkpoint) {
        check(visit.checkpointId == cp.id)
        val id = UUID.fromString(visit.id).toString()
        val payload = JSONObject()
            .put("id", id).put("created_by", destination.user).put("checkpoint_id", cp.id)
            .put("name", cp.name).put("polygon", JSONArray(cp.polygon))
            .put("captured_ms", visit.captured).put("state", visit.state).put("model", visit.model)
            .put("config", visit.config).put("quality", visit.quality)
            .put("decision", visit.decision).put("notes", visit.notes)
            .put("findings", JSONArray(visit.candidates))
        val images = mapOf("reference" to cp.reference, "visit" to visit.evidence).mapValues { (kind, name) ->
            val file = File(dir, name)
            if (!file.isFile || file.length() !in 1L..6291456L)
                throw SyncFailure("Missing or oversized $kind JPEG. Local record retained.")
            val bytes = file.readBytes()
            payload.put(kind + "_sha256", digest(bytes)).put(kind + "_bytes", bytes.size)
            bytes
        }
        fun rpc(name: String, arg: String, value: Any) {
            val body = JSONObject().put("p_org", destination.workspace).put(arg, value)
            val result = request("/rest/v1/rpc/$name", body.toString().toByteArray())
            if (String(result).trim().trim('"') != id) throw SyncFailure("Server returned an unexpected record.")
        }
        rpc("reserve_inspection", "p_payload", payload)
        for ((kind, bytes) in images) {
            val path = "inspection-evidence/${destination.workspace}/${destination.user}/$id/$kind.jpg"
            try {
                request("/storage/v1/object/$path", bytes, jpeg = true)
            } catch (_: SyncFailure) {
                // A retry may find a previous immutable upload. Only identical bytes qualify.
            }
            val remote = request("/storage/v1/object/authenticated/$path")
            if (!remote.contentEquals(bytes)) throw SyncFailure("Evidence mismatch. Upload stopped.")
        }
        rpc("finish_inspection", "p_id", id)
    }
}
