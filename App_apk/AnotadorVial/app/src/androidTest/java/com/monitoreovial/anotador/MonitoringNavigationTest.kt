package com.monitoreovial.anotador

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.junit.Assert.assertFalse

@RunWith(AndroidJUnit4::class)
class MonitoringNavigationTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    @Test fun navigationOpensRealSectionsWithoutStartingCapture() {
        compose.onNodeWithTag("start_trip").assertIsDisplayed()
        compose.onNodeWithTag("tab_1").performClick()
        compose.onNodeWithText("Recorridos guardados").assertIsDisplayed()
        compose.onNodeWithTag("tab_2").performClick()
        compose.onNodeWithText("Eventos registrados").assertIsDisplayed()
        compose.onNodeWithTag("tab_3").performClick()
        compose.onNodeWithText("Preferencias").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Tema oscuro").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("tab_4").performClick()
        compose.onNodeWithText("Estado de las rutas").assertIsDisplayed()
        compose.onNodeWithContentDescription("Información del mapa").performClick()
        compose.onNodeWithText("Cómo leer el mapa").assertIsDisplayed()
        compose.onNodeWithText("Entendido").performClick()
        compose.onNodeWithTag("tab_0").performClick()
        compose.onNodeWithTag("home_content").assertIsDisplayed()
        assertFalse(SesionActual.activa)
    }

    @Test fun technicalInformationIsAvailableOnDemand() {
        compose.onNodeWithText("Acelerómetro").assertDoesNotExist()
        compose.onNodeWithTag("home_content").performScrollToNode(hasText("Estado del dispositivo"))
        compose.onNodeWithText("Estado del dispositivo").performClick()
        compose.onNodeWithText("Acelerómetro").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText("Estado del dispositivo").performScrollTo().performClick()
        compose.onNodeWithText("Acelerómetro").assertDoesNotExist()
        compose.onNodeWithTag("tab_3").performClick()
        compose.onNodeWithText("Dirección del servidor").assertDoesNotExist()
        compose.onNodeWithText("Conexión").performScrollTo().performClick()
        compose.onNodeWithText("Dirección del servidor").performScrollTo().assertIsDisplayed()
        assertFalse(SesionActual.activa)
    }
}
