package net.xolt.freecam.config.model;

/** Shared, Minecraft-independent policy for Fair Freecam restrictions. */
public final class FairRestrictions {
    private FairRestrictions() {}

    public static boolean canFreezePlayer(boolean integratedServer, boolean publishedToLan) {
        return integratedServer && !publishedToLan;
    }

    public static boolean blocksCameraInteraction(boolean freecamEnabled, boolean playerControlEnabled) {
        return freecamEnabled && !playerControlEnabled;
    }

    public static boolean canRestoreTripod(boolean collisionFree, boolean fitsPose) {
        return collisionFree && fitsPose;
    }
}
