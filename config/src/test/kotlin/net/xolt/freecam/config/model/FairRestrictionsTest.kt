package net.xolt.freecam.config.model

import com.google.gson.JsonObject
import net.xolt.freecam.config.load.RawJsonPreservingSerializer
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class FairRestrictionsTest {
    @Test
    fun `freeze is available only in private singleplayer`() {
        assertTrue(FairRestrictions.canFreezePlayer(true, false))
        assertFalse(FairRestrictions.canFreezePlayer(true, true))
        assertFalse(FairRestrictions.canFreezePlayer(false, false))
        assertFalse(FairRestrictions.canFreezePlayer(false, true))
    }

    @Test
    fun `camera control blocks interactions but player control does not`() {
        for (enabled in listOf(false, true)) {
            for (playerControl in listOf(false, true)) {
                assertEquals(enabled && !playerControl,
                    FairRestrictions.blocksCameraInteraction(enabled, playerControl))
            }
        }
    }

    @Test
    fun `tripod requires both a collision-free destination and a fitting pose`() {
        assertTrue(FairRestrictions.canRestoreTripod(true, true))
        assertFalse(FairRestrictions.canRestoreTripod(false, true))
        assertFalse(FairRestrictions.canRestoreTripod(true, false))
        assertFalse(FairRestrictions.canRestoreTripod(false, false))
    }

    @Test
    fun `legacy visual options cannot be restored by saving configuration`() {
        val input = JsonObject()
        val visual = JsonObject()
        visual.addProperty("showSubmersion", false)
        visual.addProperty("outlinePlayer", true)
        visual.addProperty("fullBright", true)
        visual.addProperty("unknownFutureOption", true)
        input.add("visual", visual)
        input.add("collision", JsonObject().apply { addProperty("ignoreAll", true) })
        input.add("utility", JsonObject().apply {
            addProperty("allowInteract", true)
            addProperty("interactionMode", "CAMERA")
        })
        val serializer = RawJsonPreservingSerializer()
        val config = serializer.deserialize(input, ModConfigDTO::class.java)
        val savedConfig = serializer.serialize(config).asJsonObject
        val saved = savedConfig.getAsJsonObject("visual")
        assertFalse(savedConfig.has("collision"))
        assertFalse(savedConfig.getAsJsonObject("utility").has("allowInteract"))
        assertFalse(savedConfig.getAsJsonObject("utility").has("interactionMode"))
        assertFalse(saved.has("showSubmersion"))
        assertFalse(saved.has("outlinePlayer"))
        assertFalse(saved.has("fullBright"))
        assertTrue(saved.get("unknownFutureOption").asBoolean)
        assertFalse(config.utility.freezePlayer)
    }
}
