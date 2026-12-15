package org.accessproof.mobile

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

data class Destination(val project: String, val workspace: String, val user: String)
data class UploadJob(val visit: String, val destination: Destination, val state: String)

class UploadQueue(context: Context) : SQLiteOpenHelper(context, "uploads.db", null, 1) {
    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("""CREATE TABLE jobs(
            visit TEXT PRIMARY KEY NOT NULL, project TEXT NOT NULL, workspace TEXT NOT NULL,
            user TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('Queued','Uploading','Failed','Synchronised'))
        )""")
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        error("Unsupported queue schema")
    }

    fun find(id: String): UploadJob? = readableDatabase.rawQuery(
        "SELECT project,workspace,user,state FROM jobs WHERE visit=?", arrayOf(id)
    ).use { c ->
        if (c.moveToFirst()) UploadJob(id, Destination(c.getString(0), c.getString(1), c.getString(2)), c.getString(3))
        else null
    }

    fun enqueue(id: String, destination: Destination) {
        val values = ContentValues().apply {
            put("visit", id)
            put("project", destination.project)
            put("workspace", destination.workspace)
            put("user", destination.user)
            put("state", "Queued")
        }
        writableDatabase.insertWithOnConflict("jobs", null, values, SQLiteDatabase.CONFLICT_IGNORE)
        check(find(id)?.destination == destination) {
            "This visit is already tied to a different project, workspace or account."
        }
    }

    // Only the authenticated owner can resume after interruption. Never persist a token.
    fun transfer(id: String, destination: Destination, report: (String) -> Unit, upload: () -> Unit) {
        enqueue(id, destination)
        fun state(value: String) {
            val count = writableDatabase.update("jobs", ContentValues().apply { put("state", value) },
                "visit=? AND project=? AND workspace=? AND user=?",
                arrayOf(id, destination.project, destination.workspace, destination.user))
            check(count == 1)
            report(value)
        }
        if (find(id)?.state == "Synchronised") return report("Synchronised")
        state("Queued")
        state("Uploading")
        try {
            upload()
            state("Synchronised")
        } catch (failure: Exception) {
            state("Failed")
            throw failure
        }
    }
}
