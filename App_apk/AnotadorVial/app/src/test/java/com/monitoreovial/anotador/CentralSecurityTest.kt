package com.monitoreovial.anotador

import com.monitoreovial.anotador.central.CentralSession
import com.monitoreovial.anotador.central.OAuthPkce
import org.junit.Assert.*
import org.junit.Test

class CentralSecurityTest {
    @Test fun pkceUsesRfc7636ChallengeAndIndependentRandomVerifiers() {
        assertEquals("E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM",
            OAuthPkce.challenge("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"))
        val first = OAuthPkce.verifier()
        assertTrue(first.length in 43..128)
        assertTrue(first.matches(Regex("[A-Za-z0-9_-]+")))
        assertNotEquals(first, OAuthPkce.verifier())
    }
    @Test fun releaseRequiresHttpsAndRejectsCredentialsPathsAndInvalidPorts() {
        assertEquals("https://api.example", CentralSession.normalizedOrigin("https://api.example/", false))
        for (address in listOf("http://api.example", "http://127.0.0.1:8001", "https://user:pass@api.example",
            "https://api.example/v1", "https://api.example?token=private", "https://api.example:70000")) {
            try { CentralSession.normalizedOrigin(address, false); fail(address) }
            catch (_: IllegalArgumentException) { }
        }
    }
    @Test fun debugHttpIsRestrictedToLoopbackAndEmulator() {
        assertEquals("http://127.0.0.1:8001", CentralSession.normalizedOrigin("http://127.0.0.1:8001", true))
        assertEquals("http://10.0.2.2:8001", CentralSession.normalizedOrigin("http://10.0.2.2:8001", true))
        try { CentralSession.normalizedOrigin("http://192.168.1.50:8001", true); fail() }
        catch (_: IllegalArgumentException) { }
    }
}
