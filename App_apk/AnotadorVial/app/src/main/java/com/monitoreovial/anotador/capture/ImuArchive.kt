package com.monitoreovial.anotador.capture

import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest
import java.util.UUID
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

object ImuArchive {
    fun createTemporary(directory: File, annotations: File, cacheDirectory: File): File {
        val output = File(cacheDirectory, "recorrido-${UUID.randomUUID()}.zip")
        create(directory, annotations, output)
        return output
    }

    fun create(directory: File, annotations: File, output: File) {
        require(directory.isDirectory && annotations.isFile) { "Missing capture or annotations" }
        require(File(directory, "metadata.json").isFile) { "Missing capture metadata" }
        val inputs = (directory.listFiles()?.filter { it.isFile && !it.name.endsWith(".tmp") }.orEmpty() + annotations).sortedBy { it.name }
        require(inputs.map { it.name }.distinct().size == inputs.size) { "Duplicate archive entry" }
        require(inputs.none { it.name in setOf("session.json", "checksums.json") }) { "Reserved contract filename" }
        require(inputs.all { !it.name.contains('\\') && !it.name.contains(':') && !java.nio.file.Files.isSymbolicLink(it.toPath()) }) { "Unsafe capture file" }
        check(output.createNewFile()) { "Archive already exists" }
        try {
            FileOutputStream(output).use { fileOutput -> ZipOutputStream(fileOutput).use { stream ->
                val entries = mutableListOf<String>()
                fun add(name: String, input: java.io.InputStream) {
                    val hash = MessageDigest.getInstance("SHA-256")
                    var bytes = 0L
                    stream.putNextEntry(ZipEntry(name).apply { time = 0L })
                    input.use { source ->
                        val buffer = ByteArray(65536)
                        while (true) {
                            val read = source.read(buffer)
                            if (read < 0) break
                            stream.write(buffer, 0, read); hash.update(buffer, 0, read); bytes += read
                        }
                    }
                    stream.closeEntry()
                    val digest = hash.digest().joinToString("") { "%02x".format(it) }
                    entries.add("{\"path\":${jsonText(name)},\"bytes\":$bytes,\"sha256\":\"$digest\"}")
                }
                for (file in inputs) {
                    add(file.name, file.inputStream())
                }
                val session = "{\"contract_version\":\"vial-capture-min-1\",\"capture_profile\":\"capture-preview-2\",\"metadata_file\":\"metadata.json\",\"annotations_file\":${jsonText(annotations.name)}}"
                add("session.json", session.byteInputStream(Charsets.UTF_8))
                stream.putNextEntry(ZipEntry("checksums.json").apply { time = 0L })
                stream.write(("{\"contract_version\":\"vial-checksums-1\",\"files\":[" + entries.joinToString(",") + "]}").toByteArray(Charsets.UTF_8))
                stream.closeEntry(); stream.finish(); stream.flush(); fileOutput.fd.sync()
            } }
        } catch (error: Exception) {
            output.delete()
            throw error
        }
    }

    internal fun jsonText(value: String): String = buildString {
        append('"')
        for (char in value) when (char) {
            '"' -> append("\\\""); '\\' -> append("\\\\")
            '\n' -> append("\\n"); '\r' -> append("\\r"); '\t' -> append("\\t")
            else -> if (char.code < 32) append("\\u%04x".format(char.code)) else append(char)
        }
        append('"')
    }
}
