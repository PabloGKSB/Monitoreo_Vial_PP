package com.monitoreovial.anotador

import com.monitoreovial.anotador.capture.ImuArchive
import com.monitoreovial.anotador.capture.SessionProfile
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File
import java.util.zip.ZipFile

class ImuArchiveTest {
    @get:Rule val tmp = TemporaryFolder()
    @Test fun bundlesRawMetadataAndAnnotationsWithoutTemporaryFiles() {
        val folder = tmp.newFolder("imu")
        File(folder, "metadata.json").writeText("{\"state\":\"COMPLETED\"}")
        File(folder, "accelerometer.csv").writeText("raw\n")
        File(folder, "metadata.json.tmp").writeText("partial")
        val annotations = tmp.newFile("annotations.csv").apply { writeText("annotations\n") }
        val output = File(tmp.root, "session.zip")
        ImuArchive.create(folder, annotations, output)
        ZipFile(output).use { zip ->
            assertEquals(setOf("metadata.json", "accelerometer.csv", "annotations.csv", "session.json", "checksums.json"), zip.entries().asSequence().map { it.name }.toSet())
            assertEquals("raw\n", zip.getInputStream(zip.getEntry("accelerometer.csv")).bufferedReader().use { it.readText() })
        }
    }
    @Test fun refusesToReplaceExistingArchive() {
        val folder = tmp.newFolder("imu")
        File(folder, "metadata.json").writeText("{}")
        val annotations = tmp.newFile("annotations.csv")
        val output = tmp.newFile("existing.zip").apply { writeText("preserve") }
        try { ImuArchive.create(folder, annotations, output); fail("Expected refusal") }
        catch (_: IllegalStateException) { }
        assertEquals("preserve", output.readText())
    }
    @Test fun refusesSessionWithoutMetadata() {
        val output = File(tmp.root, "missing.zip")
        try { ImuArchive.create(tmp.newFolder("imu"), tmp.newFile("annotations.csv"), output); fail("Expected refusal") }
        catch (_: IllegalArgumentException) { }
        assertFalse(output.exists())
    }
    @Test fun preparesDistinctUploadArchivesAndPreservesExistingCacheFiles() {
        val folder = tmp.newFolder("capture")
        File(folder, "metadata.json").writeText("{\"state\":\"COMPLETED\"}")
        File(folder, "accelerometer.csv").writeText("raw\n")
        val annotations = tmp.newFile("marks.csv").apply { writeText("annotations\n") }
        val cache = tmp.newFolder("cache")
        val retained = File(cache, "retained.zip").apply { writeText("preserve") }

        val first = ImuArchive.createTemporary(folder, annotations, cache)
        val second = ImuArchive.createTemporary(folder, annotations, cache)

        assertNotEquals(first, second)
        assertEquals(cache, first.parentFile)
        assertEquals("preserve", retained.readText())
        for (archive in listOf(first, second)) {
            ZipFile(archive).use { zip ->
                assertEquals(setOf("metadata.json", "accelerometer.csv", "marks.csv", "session.json", "checksums.json"),
                    zip.entries().asSequence().map { it.name }.toSet())
                assertEquals("raw\n", zip.getInputStream(zip.getEntry("accelerometer.csv"))
                    .bufferedReader().use { it.readText() })
            }
        }
        assertArrayEquals(first.readBytes(), second.readBytes())
    }
    @Test fun failedUploadPreparationLeavesCacheAndSourceIntact() {
        val folder = tmp.newFolder("incomplete-capture")
        val annotations = tmp.newFile("incomplete-marks.csv").apply { writeText("preserve marks") }
        val cache = tmp.newFolder("failed-upload-cache")

        try { ImuArchive.createTemporary(folder, annotations, cache); fail("Expected refusal") }
        catch (_: IllegalArgumentException) { }

        assertTrue(cache.listFiles()!!.isEmpty())
        assertEquals("preserve marks", annotations.readText())
        assertTrue(folder.isDirectory)
    }
    @Test fun writesCrossLanguageContractFixtureAndPreservesRaw() {
        val folder = tmp.newFolder("contract-source")
        val metadata = """{"schema_version":"capture-preview-2","state":"COMPLETED","origin_monotonic_ns":"1000000000","origin_epoch_ms":1790614908223,"annotation_origin_monotonic_ms":1000,"annotations_file":"marks.csv","session_profile":${SessionProfile(mapOf("vehicle_id" to "synthetic-test", "pass_index" to "1")).toJson()}}"""
        File(folder, "metadata.json").writeText(metadata)
        val clock = (0..3).map { i -> "${1000000000L + i * 10000000L},${1790614908223L + i * 10L},${i / 100.0}," }
        for ((name,header,row) in listOf(
            Triple("accelerometer.csv","x,y,z","0,0,9.8"), Triple("linear_acceleration.csv","x,y,z","0,0,0.1"),
            Triple("gyroscope.csv","x,y,z","0,0,0.01"), Triple("gravity.csv","x,y,z","0,0,9.8"),
            Triple("rotation_vector.csv","qx,qy,qz,qw","0,0,0,1"),
            Triple("gps.csv","latitude,longitude,speed_mps,horizontal_accuracy_m","-35,-71,1,4"))) {
            File(folder,name).writeText("sensor_timestamp_ns,epoch_ms_derived,seconds_elapsed,$header\n" + clock.joinToString("") { it + row + "\n" })
        }
        val annotations = tmp.newFile("marks.csv").apply { writeText("trip_id,epoch_ms,elapsed_ms,event_type\ncontract-test,1790614908233,10,BACHE\n") }
        val output = File("build/contract-fixture/cross-contract.zip").absoluteFile
        output.parentFile.mkdirs(); if (output.exists()) check(output.delete())
        ImuArchive.create(folder,annotations,output)
        assertEquals(metadata,File(folder,"metadata.json").readText())
        ZipFile(output).use { zip ->
            assertEquals(10,zip.size())
            assertTrue(zip.getInputStream(zip.getEntry("checksums.json")).bufferedReader().readText().contains("vial-checksums-1"))
        }
    }
}
