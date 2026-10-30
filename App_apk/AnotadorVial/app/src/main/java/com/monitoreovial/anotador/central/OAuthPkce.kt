package com.monitoreovial.anotador.central

import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Base64

object OAuthPkce {
    fun verifier(): String = Base64.getUrlEncoder().withoutPadding()
        .encodeToString(ByteArray(64).also { SecureRandom().nextBytes(it) })
    fun challenge(verifier: String): String = Base64.getUrlEncoder().withoutPadding()
        .encodeToString(MessageDigest.getInstance("SHA-256").digest(verifier.toByteArray(Charsets.US_ASCII)))
}
