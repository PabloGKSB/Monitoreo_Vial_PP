package com.monitoreovial.anotador

import com.monitoreovial.anotador.central.MapFilters
import java.net.URLDecoder
import java.time.ZoneId
import org.junit.Assert.*
import org.junit.Test

class MapFiltersTest {
    @Test fun datesAreZonedAndEndIsInclusive() {
        val q = URLDecoder.decode(MapFilters("2026-11-30", "2026-11-30", "report", "CAMINO_MALO", "-72,-39,-71,-38").query(ZoneId.of("America/Santiago")), "UTF-8")
        assertTrue(q.contains("since=2026-11-30T03:00:00Z"))
        assertTrue(q.contains("until=2026-12-01T03:00:00Z"))
        assertTrue(q.contains("kind=report") && q.contains("event_type=CAMINO_MALO"))
        assertTrue(q.contains("bbox=-72.0,-39.0,-71.0,-38.0"))
        assertEquals("", MapFilters().query())
    }
    @Test fun rejectsWrongDatesKindsAndAreas() {
        for (f in listOf(MapFilters("2026-12-01","2026-11-30"), MapFilters(since="30/11/2026"),
            MapFilters(kind="unknown"), MapFilters(eventType="unknown"), MapFilters(bbox="NaN,0,1,2"),
            MapFilters(bbox="2,0,1,2"), MapFilters(bbox="-181,0,1,2"), MapFilters(bbox="0,,1,2"))) {
            try { f.query(); fail("Invalid filter accepted") } catch (_: IllegalArgumentException) { }
        }
    }
}
