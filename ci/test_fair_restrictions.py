"""Guard against restoring removed upstream features during synchronization."""
from pathlib import Path
import re
import tomllib
import unittest

ROOT = Path(__file__).resolve().parent.parent
COMMON = ROOT / "common/src/main"
JAVA = COMMON / "java/net/xolt/freecam"
CONFIG = ROOT / "config/src/main/java/net/xolt/freecam/config/model/ModConfigDTO.java"
CLOTH = ROOT / "cloth-config/src/main/java/net/xolt/freecam/config/gui/ModConfigScreenFactory.java"


class FairRestrictionsSourceTest(unittest.TestCase):
    def test_removed_render_and_collision_mixins_stay_removed(self):
        mixins = (COMMON / "resources/freecam-common.mixins.json5").read_text()
        for name in ("FullBrightMixin", "BlockStateBaseMixin", "InBlockOverlayMixin", "EnablePlayerOutlineMixin"):
            with self.subTest(mixin=name):
                self.assertNotIn(f'"{name}"', mixins)
                self.assertFalse((JAVA / f"mixins/{name}.java").exists())
        self.assertNotIn("FogType.NONE", (JAVA / "mixins/CameraMixin.java").read_text())

    def test_camera_retains_physical_collision_and_piston_reaction(self):
        camera = (JAVA / "util/FreeCamera.java").read_text()
        self.assertNotRegex(camera, r"\bnoPhysics\s*=\s*true")
        self.assertNotRegex(camera, r"return\s+PushReaction\.IGNORE")
        self.assertIn("NORMAL -> PUSH_PULL", camera)
        self.assertIn("return PushReaction.PUSH_PULL;", camera)
        self.assertIn("getClientLevel().noCollision(this, getBoundingBox())", camera)
        self.assertIn("wouldNotSuffocateAtTargetPose(getPose())", camera)
        self.assertIn("if (!freeCamera.canRestorePosition())", (JAVA / "Freecam.java").read_text())

    def test_removed_options_have_no_config_fields_or_keybindings(self):
        config = CONFIG.read_text()
        for field in ("ignoreAll", "fullBright", "allowInteract", "showSubmersion", "outlinePlayer"):
            self.assertNotRegex(config, rf"\bpublic\s+boolean\s+{field}\b")
        self.assertNotIn("KEY_OUTLINE_TOGGLE", (JAVA / "config/ModBindings.java").read_text())
        self.assertNotIn("outlinePlayer", CLOTH.read_text())
        self.assertNotIn("showSubmersion", CLOTH.read_text())

    def test_every_locale_excludes_removed_settings(self):
        locales = list((ROOT / "i18n/src/main").glob("*/config.toml"))
        self.assertTrue(locales)
        for path in locales:
            with self.subTest(locale=path.parent.name):
                with path.open("rb") as file:
                    config = tomllib.load(file)["freecam"]["config"]
                self.assertNotIn("collision", config)
                for key in ("fullBright", "outlinePlayer", "showSubmersionFog"):
                    self.assertNotIn(key, config["visual"])
                self.assertNotIn("interact", config["utility"])
                with (path.parent / "keybinds.toml").open("rb") as file:
                    bindings = tomllib.load(file)["key"]["freecam"]
                self.assertNotIn("outlinePlayer", bindings)

    def test_runtime_and_ui_share_freeze_restriction(self):
        self.assertIn("ModConfig.isFreezePlayerAvailable()", CLOTH.read_text())
        self.assertIn("ModConfig.isFreezePlayerAvailable()", (JAVA / "config/model/ModConfigImpl.java").read_text())
        self.assertIn("server.isPublished()", (JAVA / "config/ModConfig.java").read_text())


if __name__ == "__main__":
    unittest.main()
