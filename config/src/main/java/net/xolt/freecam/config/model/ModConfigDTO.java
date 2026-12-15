package net.xolt.freecam.config.model;

import com.google.gson.JsonObject;
import net.xolt.freecam.config.load.RawJsonHolder;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

public class ModConfigDTO implements RawJsonHolder {

    private transient @Nullable JsonObject rawJson;

    @Override
    public void setRawJson(@Nullable JsonObject rawJson) {
        this.rawJson = rawJson;
        // Do not retain removed Fair Freecam options when saving an older configuration.
        if (rawJson != null) {
            rawJson.remove("collision");
            if (rawJson.has("utility") && rawJson.get("utility").isJsonObject()) {
                JsonObject utility = rawJson.getAsJsonObject("utility");
                utility.remove("allowInteract");
                utility.remove("interactionMode");
            }
        }
        if (rawJson != null && rawJson.has("visual") && rawJson.get("visual").isJsonObject()) {
            JsonObject visual = rawJson.getAsJsonObject("visual");
            visual.remove("showSubmersion");
            visual.remove("outlinePlayer");
            visual.remove("fullBright");
        }
    }

    @Override
    public @Nullable JsonObject getRawJson() {
        return rawJson;
    }

    public MovementConfig movement = new MovementConfig();
    public static class MovementConfig {
        public FlightMode flightMode = FlightMode.DEFAULT;
        public double horizontalSpeed = 1.0;
        public double verticalSpeed = 1.0;
    }

    public VisualConfig visual = new VisualConfig();
    public static class VisualConfig {
        public Perspective perspective = Perspective.INSIDE;
        public boolean showPlayer = true;
        public boolean showHand = false;
    }

    public UtilityConfig utility = new UtilityConfig();
    public static class UtilityConfig {
        public boolean disableOnDamage = true;
        public boolean freezePlayer = false;
    }

    public ServerConfig servers = new ServerConfig();
    public static class ServerConfig {
        public ServerRestriction mode = ServerRestriction.NONE;

        // These must be mutable lists, so no Collections.emptyList()
        public List<String> whitelist = new ArrayList<>();
        public List<String> blacklist = new ArrayList<>();
    }

    public NotificationConfig notification = new NotificationConfig();
    public static class NotificationConfig {
        public boolean notifyFreecam = true;
        public boolean notifyTripod = true;
    }

    public enum ServerRestriction {
        NONE, WHITELIST, BLACKLIST
    }
}
