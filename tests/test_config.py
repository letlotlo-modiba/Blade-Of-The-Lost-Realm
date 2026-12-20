import unittest
import json
import tempfile
from pathlib import Path
from config.configuration_loader import (
    Config,
    ConfigurationError,
    load_config,
    DisplayConfig,
    CombatConfig,
    AudioConfig,
    AIConfig,
    SaveConfig,
    EnemyConfig,
    PlayerConfig,
    RealmsConfig,
    GameplayConfig,
    ControlsConfig,
)
from core.player import Player
from core.enemy import Enemy


class TestConfigLoader(unittest.TestCase):
    def setUp(self):
        self.config_path = Path(__file__).parent.parent / "config" / "configuration.json"
        with open(self.config_path, "r", encoding="utf-8") as f:
            self.data = json.load(f)
        self.config = Config(self.data)

    # --- EXISTING TESTS (PRESERVED) ---
    def test_load_game_config(self):
        self.assertEqual(self.config.game.get_title(), "Blade Of The Lost Realm")
        self.assertEqual(self.config.game.get_version(), "0.1.0")
        self.assertTrue(self.config.game.is_debug())
        self.assertEqual(self.config.game.get_language(), "en")

    def test_load_player_stats(self):
        stats = self.config.player.get_player_stats("warrior")
        self.assertEqual(stats["health"], 120)
        self.assertEqual(stats["strength"], 15)

    def test_load_enemy_stats(self):
        enemy_stats = self.config.enemy.get_base_stats()
        self.assertEqual(enemy_stats["health"], 80)
        self.assertEqual(enemy_stats["damage"], 12)

    def test_load_ai_config(self):
        self.assertEqual(self.config.ai.get_aggression(), 0.7)
        self.assertEqual(self.config.ai.get_reaction_time(), 0.3)
        self.assertEqual(self.config.ai.get_pathfinding(), "A*")

    def test_load_combat_config(self):
        combat = self.config.combat.get_all()
        self.assertIn("crit_chance", combat)
        self.assertIn("dodge_chance", combat)

    # --- NEW SECTION ACCESS TESTS ---
    def test_display_config(self):
        self.assertEqual(self.config.display.get_width(), 1920)
        self.assertEqual(self.config.display.get_height(), 1080)
        self.assertEqual(self.config.display.get_resolution(), {"width": 1920, "height": 1080})
        self.assertFalse(self.config.display.is_fullscreen())
        self.assertEqual(self.config.display.get_fps_limit(), 60)
        self.assertTrue(self.config.display.is_vsync())

    def test_audio_config(self):
        self.assertEqual(self.config.audio.get_master_volume(), 0.8)
        self.assertEqual(self.config.audio.get_music_volume(), 0.6)
        self.assertEqual(self.config.audio.get_effects_volume(), 0.7)
        self.assertFalse(self.config.audio.is_muted())

    def test_gameplay_config(self):
        default_stats = self.config.gameplay.get_default_player_stats()
        self.assertEqual(default_stats["health"], 100)
        self.assertEqual(default_stats["mana"], 50)
        self.assertEqual(self.config.gameplay.get_max_level(), 50)
        self.assertEqual(self.config.gameplay.get_difficulty(), "normal")
        self.assertTrue(self.config.gameplay.is_autosave_enabled())

    def test_realms_config(self):
        realms = self.config.realms.get_realms()
        self.assertIn("mortal", realms)
        self.assertIn("shadow", realms)
        self.assertIn("astral", realms)
        self.assertIn("beast", realms)
        mortal = self.config.realms.get_realm("mortal")
        self.assertEqual(mortal["enemy_spawn_rate"], 1.0)
        with self.assertRaises(ConfigurationError):
            self.config.realms.get_realm("unknown_realm")

    def test_controls_config(self):
        self.assertEqual(self.config.controls.get_mapping("move_up"), "W")
        self.assertEqual(self.config.controls.get_mapping("move_down"), "S")
        self.assertEqual(self.config.controls.get_mapping("move_left"), "A")
        self.assertEqual(self.config.controls.get_mapping("move_right"), "D")
        controls = self.config.controls.get_all_controls()
        self.assertIn("attack", controls)
        self.assertIn("ability", controls)

    def test_save_config(self):
        self.assertEqual(self.config.save.get_autosave_interval(), 300)
        self.assertEqual(self.config.save.get_max_save_slots(), 3)

    def test_meta_config(self):
        self.assertEqual(self.config.meta.get_author(), "Letlotlo Modiba")
        self.assertEqual(self.config.meta.get_created_date(), "2026-04-24")

    def test_enemy_scaling_and_player_classes(self):
        scaling = self.config.enemy.get_scaling()
        self.assertEqual(scaling["health_per_level"], 10)
        self.assertEqual(scaling["damage_per_level"], 2)

        classes = self.config.player.get_classes()
        self.assertIn("warrior", classes)
        self.assertIn("mage", classes)
        mage_stats = self.config.player.get_player_stats("mage")
        self.assertEqual(mage_stats["mana"], 120)

        with self.assertRaises(ConfigurationError):
            self.config.player.get_player_stats("nonexistent_class")

    def test_combat_details(self):
        self.assertEqual(self.config.combat.get_crit_chance(), 0.1)
        self.assertEqual(self.config.combat.get_crit_multiplier(), 1.5)
        self.assertEqual(self.config.combat.get_dodge_chance(), 0.05)
        self.assertEqual(self.config.combat.get_base_damage(), 10)
        cds = self.config.combat.get_cooldowns()
        self.assertIn("light", cds)
        self.assertIn("heavy", cds)
        self.assertIn("ability", cds)
        # Test dictionary-like access
        self.assertEqual(self.config.combat["crit_chance"], 0.1)
        self.assertIn("dodge_chance", self.config.combat)

    def test_get_section(self):
        self.assertIsNotNone(self.config.get_section("game"))
        self.assertIsNone(self.config.get_section("nonexistent_section"))

    # --- FILE LOADING & ERROR HANDLING TESTS ---
    def test_load_config_helper(self):
        cfg = load_config(self.config_path)
        self.assertEqual(cfg.game.get_title(), "Blade Of The Lost Realm")

    def test_load_default_config(self):
        cfg = load_config()
        self.assertIsNotNone(cfg)

    def test_file_not_found_raises(self):
        with self.assertRaises(ConfigurationError):
            Config.from_file(Path("/nonexistent/path/to/config.json"))

    def test_malformed_json_raises(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write("{ invalid_json: true, }")
            temp_path = Path(f.name)

        try:
            with self.assertRaises(ConfigurationError):
                Config.from_file(temp_path)
        finally:
            temp_path.unlink()

    def test_root_not_dict_raises(self):
        with self.assertRaises(ConfigurationError):
            Config(["item1", "item2"])

    def test_missing_top_level_section_raises(self):
        bad_data = dict(self.data)
        del bad_data["combat"]
        with self.assertRaises(ConfigurationError):
            Config(bad_data)

    # --- VALIDATION & RANGE TESTS ---
    def test_display_validation(self):
        # Missing resolution
        with self.assertRaises(ConfigurationError):
            DisplayConfig({})
        # Missing width
        with self.assertRaises(ConfigurationError):
            DisplayConfig({"resolution": {"height": 1080}})
        # Non-positive width
        with self.assertRaises(ConfigurationError):
            DisplayConfig({"resolution": {"width": -1920, "height": 1080}})
        with self.assertRaises(ConfigurationError):
            DisplayConfig({"resolution": {"width": 0, "height": 1080}})
        # Invalid type for width
        with self.assertRaises(ConfigurationError):
            DisplayConfig({"resolution": {"width": "1920", "height": 1080}})
        # Boolean passed as width
        with self.assertRaises(ConfigurationError):
            DisplayConfig({"resolution": {"width": True, "height": 1080}})
        # Invalid fps limit
        with self.assertRaises(ConfigurationError):
            DisplayConfig({"resolution": {"width": 1920, "height": 1080}, "fps_limit": -60})

    def test_audio_validation(self):
        # Missing volume
        with self.assertRaises(ConfigurationError):
            AudioConfig({"master_volume": 0.5})
        # Volume > 1.0
        with self.assertRaises(ConfigurationError):
            AudioConfig({"master_volume": 1.5, "music_volume": 0.5, "effects_volume": 0.5})
        # Volume < 0.0
        with self.assertRaises(ConfigurationError):
            AudioConfig({"master_volume": -0.1, "music_volume": 0.5, "effects_volume": 0.5})
        # Boolean volume
        with self.assertRaises(ConfigurationError):
            AudioConfig({"master_volume": True, "music_volume": 0.5, "effects_volume": 0.5})

    def test_combat_validation(self):
        valid_base = {
            "crit_chance": 0.1,
            "crit_multiplier": 1.5,
            "dodge_chance": 0.05
        }
        # Negative crit chance
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, crit_chance=-0.1))
        # Crit chance > 1.0
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, crit_chance=1.5))
        # Negative dodge chance
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, dodge_chance=-0.05))
        # Dodge chance > 1.0
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, dodge_chance=1.05))
        # Crit multiplier < 1.0
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, crit_multiplier=0.5))
        # Negative base damage
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, base_damage=-5))
        # Invalid cooldowns type
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, cooldowns="not_a_dict"))
        # Negative cooldown
        with self.assertRaises(ConfigurationError):
            CombatConfig(dict(valid_base, cooldowns={"light": -1}))

    def test_ai_validation(self):
        # Aggression > 1.0
        with self.assertRaises(ConfigurationError):
            AIConfig({"aggression": 1.2, "reaction_time": 0.3, "pathfinding": "A*"})
        # Aggression < 0.0
        with self.assertRaises(ConfigurationError):
            AIConfig({"aggression": -0.1, "reaction_time": 0.3, "pathfinding": "A*"})
        # Negative reaction time
        with self.assertRaises(ConfigurationError):
            AIConfig({"aggression": 0.5, "reaction_time": -1.0, "pathfinding": "A*"})
        # Non-string pathfinding
        with self.assertRaises(ConfigurationError):
            AIConfig({"aggression": 0.5, "reaction_time": 0.3, "pathfinding": 123})

    def test_enemy_validation(self):
        # Base health <= 0
        with self.assertRaises(ConfigurationError):
            EnemyConfig({"base_health": 0, "base_damage": 10})
        # Negative damage
        with self.assertRaises(ConfigurationError):
            EnemyConfig({"base_health": 50, "base_damage": -10})
        # Non-dict scaling
        with self.assertRaises(ConfigurationError):
            EnemyConfig({"base_health": 50, "base_damage": 10, "scaling": "invalid"})

    def test_save_validation(self):
        # Non-positive autosave interval
        with self.assertRaises(ConfigurationError):
            SaveConfig({"autosave_interval": 0, "max_save_slots": 3})
        # Non-positive max save slots
        with self.assertRaises(ConfigurationError):
            SaveConfig({"autosave_interval": 300, "max_save_slots": -1})

    def test_player_validation(self):
        # Classes not a dict
        with self.assertRaises(ConfigurationError):
            PlayerConfig({"classes": ["warrior"]})
        # Missing stats
        with self.assertRaises(ConfigurationError):
            PlayerConfig({"classes": {"warrior": {}}})
        # Negative stat
        with self.assertRaises(ConfigurationError):
            PlayerConfig({"classes": {"warrior": {"stats": {"health": -10}}}})

    # --- INTEGRATION WITH GAMEPLAY SYSTEMS ---
    def test_player_integration_with_combat_config(self):
        custom_combat = CombatConfig({
            "crit_chance": 0.1,
            "crit_multiplier": 1.5,
            "dodge_chance": 0.05,
            "cooldowns": {"light": 3, "heavy": 4, "ability": 5},
            "ability_cost": 25
        })
        stats = {"health": 100, "mana": 50, "strength": 10, "intelligence": 10}
        player = Player(stats, combat_config=custom_combat)

        self.assertEqual(player.ability_cost, 25)
        self.assertEqual(player.cooldown_durations["light"], 3)
        self.assertEqual(player.cooldown_durations["heavy"], 4)
        self.assertEqual(player.cooldown_durations["ability"], 5)

        # Use ability spends configured 25 mana and sets cooldown to 5
        player.use_ability()
        self.assertEqual(player.mana, 25)
        self.assertEqual(player.cooldowns["ability"], 5)

    def test_enemy_integration_with_ai_config(self):
        custom_ai = AIConfig({
            "aggression": 0.8,
            "reaction_time": 0.2,
            "pathfinding": "A*",
            "retreat_threshold": 0.1,
            "aggression_threshold": 0.7
        })
        enemy = Enemy({"health": 100, "damage": 10}, custom_ai)
        self.assertEqual(enemy.retreat_threshold, 0.1)
        self.assertEqual(enemy.aggression_threshold, 0.7)

        # Health 50 is > 100 * 0.1 (so doesn't retreat) and aggression 0.8 > 0.7 (attacks)
        enemy.take_damage(50)
        self.assertEqual(enemy.decide_action(), "attack")

        # Health 5 < 100 * 0.1 (retreats)
        enemy.take_damage(45)
        self.assertEqual(enemy.decide_action(), "retreat")


if __name__ == "__main__":
    unittest.main()
