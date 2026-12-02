package com.monitoreovial.anotador

import com.monitoreovial.anotador.capture.CapturePowerLease
import org.junit.Assert.*
import org.junit.Test

class CapturePowerLeaseTest {
    @Test fun protectsBeyondOriginalTimeoutAndReleasesOnce() {
        var now = 0L
        var deadline = 0L
        var acquisitions = 0
        var releases = 0
        val lease = CapturePowerLease({ now }, { timeout ->
            assertEquals(120_000L, timeout)
            acquisitions++; deadline = now + timeout
        }, { deadline > now }, { releases++; deadline = 0 })
        lease.start()
        repeat(1_201) { now += 500; lease.refresh(); assertTrue(deadline > now) }
        assertTrue(acquisitions in 20..22)
        lease.close(); lease.close()
        assertEquals(1, releases)
        now += 500_000; lease.refresh()
        assertEquals(1, releases)
    }

    @Test fun expiredLeaseIsReportedInsteadOfSilentlyClaimingContinuity() {
        var now = 0L
        var deadline = 0L
        val lease = CapturePowerLease({ now }, { deadline = now + it }, { deadline > now }, { deadline = 0 })
        lease.start(); now = 120_001
        assertThrows(IllegalStateException::class.java) { lease.refresh() }
        lease.close()
    }

    @Test fun acquisitionFailureReleasesPartialResourceAndPreventsRestart() {
        var held = false
        var releases = 0
        val lease = CapturePowerLease({ 0 }, { held = true; error("denied") }, { held }, { held = false; releases++ })
        assertThrows(IllegalStateException::class.java) { lease.start() }
        assertFalse(held); assertEquals(1, releases)
        lease.close(); lease.refresh()
        assertThrows(IllegalStateException::class.java) { lease.start() }
        assertEquals(1, releases)
    }

    @Test fun destructionBeforeInitializationCannotAcquireALateLock() {
        var acquired = false
        val lease = CapturePowerLease({ 0 }, { acquired = true }, { acquired }, { acquired = false })
        lease.close()
        assertThrows(IllegalStateException::class.java) { lease.start() }
        assertFalse(acquired)
    }
}
