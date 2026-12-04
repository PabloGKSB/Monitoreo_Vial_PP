package com.monitoreovial.anotador.capture

/** A bounded, renewable CPU lease for one user-started capture. Never wakes the screen. */
class CapturePowerLease(
    private val nowMs: () -> Long,
    private val acquire: (Long) -> Unit,
    private val held: () -> Boolean,
    private val release: () -> Unit
) : AutoCloseable {
    companion object {
        const val TIMEOUT_MS = 120_000L
        const val RENEW_AFTER_MS = 30_000L
    }
    private var active = false
    private var closed = false
    private var renewedAt = 0L

    @Synchronized fun start() {
        check(!active && !closed) { "Capture power lease cannot be restarted" }
        try {
            acquire(TIMEOUT_MS)
            check(held()) { "No se pudo mantener activo el procesador" }
            renewedAt = nowMs()
            active = true
        } catch (error: Exception) {
            close()
            throw error
        }
    }

    @Synchronized fun refresh() {
        if (!active || closed) return
        check(held()) { "Se interrumpio la proteccion de continuidad de captura" }
        val now = nowMs()
        if (now - renewedAt >= RENEW_AFTER_MS) {
            acquire(TIMEOUT_MS)
            renewedAt = now
        }
    }

    @Synchronized override fun close() {
        if (closed) return
        closed = true
        active = false
        if (held()) release()
    }
}
