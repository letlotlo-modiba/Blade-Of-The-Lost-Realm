import json
from pathlib import Path


class ConfigurationError(ValueError):
    """Raised when configuration loading or validation fails."""
    pass


class BaseConfig:
    def __init__(self, data, section_name):
        if not isinstance(data, dict):
            raise ConfigurationError(
                f"Section '{section_name}' must be a dictionary, got {type(data).__name__}"
            )
        self.data = data
        self.section_name = section_name

    def _get(self, key, default=None):
        if key not in self.data:
            if default is not None:
                return default
            raise ConfigurationError(f"Missing '{key}' in {self.section_name} configuration")
        return self.data[key]

    def get(self, key, default=None):
        return self.data.get(key, default)

    def __getitem__(self, key):
        return self._get(key)

    def __contains__(self, key):
        return key in self.data

    def _validate_required(self, required_keys):
        for key in required_keys:
            if key not in self.data:
                raise ConfigurationError(f"Missing '{key}' in {self.section_name} configuration")

    def _validate_type(self, key, expected_type):
        value = self._get(key)
        # Prevent bool being accepted as int or float in isinstance check
        if expected_type in (int, float) and isinstance(value, bool):
            raise ConfigurationError(
                f"Invalid type for '{key}' in {self.section_name}. "
                f"Expected {expected_type.__name__}, got bool"
            )
        if isinstance(expected_type, tuple) and any(t in (int, float) for t in expected_type) and isinstance(value, bool):
            raise ConfigurationError(
                f"Invalid type for '{key}' in {self.section_name}. Expected number, got bool"
            )
        valid_types = (int, float) if expected_type is float else expected_type
        if not isinstance(value, valid_types):
            expected_name = "float or int" if expected_type is float else (
                expected_type.__name__ if hasattr(expected_type, "__name__") else str(expected_type)
            )
            raise ConfigurationError(
                f"Invalid type for '{key}' in {self.section_name}. "
                f"Expected {expected_name}, got {type(value).__name__}"
            )

    def _validate_non_empty_str(self, key):
        self._validate_type(key, str)
        value = self._get(key)
        if not value.strip():
            raise ConfigurationError(
                f"Value for '{key}' in {self.section_name} must not be empty or whitespace only"
            )

    def _validate_range(self, key, min_val=None, max_val=None):
        value = self._get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ConfigurationError(
                f"Invalid type for '{key}' in {self.section_name}. Expected number, got {type(value).__name__}"
            )
        if min_val is not None and value < min_val:
            raise ConfigurationError(
                f"Value for '{key}' in {self.section_name} ({value}) must be >= {min_val}"
            )
        if max_val is not None and value > max_val:
            raise ConfigurationError(
                f"Value for '{key}' in {self.section_name} ({value}) must be <= {max_val}"
            )

    def _validate_positive_int(self, key):
        self._validate_type(key, int)
        value = self._get(key)
        if value <= 0:
            raise ConfigurationError(
                f"Value for '{key}' in {self.section_name} must be a positive integer, got {value}"
            )

    def _validate_non_negative_int(self, key):
        self._validate_type(key, int)
        value = self._get(key)
        if value < 0:
            raise ConfigurationError(
                f"Value for '{key}' in {self.section_name} must be a non-negative integer, got {value}"
            )

    def _validate_positive_number(self, key):
        self._validate_type(key, (int, float))
        value = self._get(key)
        if value <= 0:
            raise ConfigurationError(
                f"Value for '{key}' in {self.section_name} must be a positive number, got {value}"
            )

    def _validate_non_negative_number(self, key):
        self._validate_type(key, (int, float))
        value = self._get(key)
        if value < 0:
            raise ConfigurationError(
                f"Value for '{key}' in {self.section_name} must be a non-negative number, got {value}"
            )

    def _validate_probability(self, key):
        self._validate_type(key, float)
        self._validate_range(key, 0.0, 1.0)


class GameConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Game")
        self._validate_required(["title", "version"])
        self._validate_non_empty_str("title")
        self._validate_non_empty_str("version")
        if "debug" in self.data:
            self._validate_type("debug", bool)
        if "language" in self.data:
            self._validate_non_empty_str("language")

    def get_title(self):
        return self._get("title")

    def get_version(self):
        return self._get("version")

    def is_debug(self):
        return self.get("debug", False)

    def get_language(self):
        return self.get("language", "en")


class DisplayConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Display")
        self._validate_required(["resolution"])
        res = self._get("resolution")
        if not isinstance(res, dict):
            raise ConfigurationError("Invalid type for 'resolution' in Display. Expected dict")
        if "width" not in res or "height" not in res:
            raise ConfigurationError("Missing 'width' or 'height' in Display resolution configuration")

        for dim in ("width", "height"):
            val = res[dim]
            if isinstance(val, bool) or not isinstance(val, int):
                raise ConfigurationError(
                    f"Invalid type for resolution '{dim}' in Display. Expected int, got {type(val).__name__}"
                )
            if val <= 0:
                raise ConfigurationError(
                    f"Resolution '{dim}' in Display must be a positive integer, got {val}"
                )

        if "fullscreen" in self.data:
            self._validate_type("fullscreen", bool)
        if "fps_limit" in self.data:
            self._validate_positive_int("fps_limit")
        if "vsync" in self.data:
            self._validate_type("vsync", bool)

    def get_resolution(self):
        res = self._get("resolution")
        return {"width": res["width"], "height": res["height"]}

    def get_width(self):
        return self._get("resolution")["width"]

    def get_height(self):
        return self._get("resolution")["height"]

    def is_fullscreen(self):
        return self.get("fullscreen", False)

    def get_fps_limit(self):
        return self.get("fps_limit", 60)

    def is_vsync(self):
        return self.get("vsync", True)


class AudioConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Audio")
        self._validate_required(["master_volume", "music_volume", "effects_volume"])
        for vol_key in ("master_volume", "music_volume", "effects_volume"):
            self._validate_probability(vol_key)
        if "mute" in self.data:
            self._validate_type("mute", bool)

    def get_master_volume(self):
        return self._get("master_volume")

    def get_music_volume(self):
        return self._get("music_volume")

    def get_effects_volume(self):
        return self._get("effects_volume")

    def is_muted(self):
        return self.get("mute", False)


class GameplayConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Gameplay")
        if "default_player_stats" in self.data:
            stats = self._get("default_player_stats")
            if not isinstance(stats, dict):
                raise ConfigurationError("Invalid type for 'default_player_stats' in Gameplay. Expected dict")
            if "health" in stats:
                val = stats["health"]
                if isinstance(val, bool) or not isinstance(val, (int, float)) or val <= 0:
                    raise ConfigurationError(
                        "Stat 'health' in Gameplay default_player_stats must be a positive number"
                    )
            if "mana" in stats:
                val = stats["mana"]
                if isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0:
                    raise ConfigurationError(
                        "Stat 'mana' in Gameplay default_player_stats must be a non-negative number"
                    )
            for k, val in stats.items():
                if k not in ("health", "mana"):
                    if isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0:
                        raise ConfigurationError(
                            f"Stat '{k}' in Gameplay default_player_stats must be a non-negative number"
                        )
        if "max_level" in self.data:
            self._validate_positive_int("max_level")
        if "difficulty" in self.data:
            self._validate_non_empty_str("difficulty")
        if "autosave" in self.data:
            self._validate_type("autosave", bool)

    def get_default_player_stats(self):
        return self.get("default_player_stats", {"health": 100, "mana": 50})

    def get_max_level(self):
        return self.get("max_level", 50)

    def get_difficulty(self):
        return self.get("difficulty", "normal")

    def is_autosave_enabled(self):
        return self.get("autosave", True)


class CombatConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Combat")
        self._validate_required(["crit_chance", "crit_multiplier", "dodge_chance"])
        self._validate_probability("crit_chance")
        self._validate_probability("dodge_chance")
        self._validate_type("crit_multiplier", float)
        self._validate_range("crit_multiplier", min_val=1.0)

        if "base_damage" in self.data:
            self._validate_non_negative_number("base_damage")

        if "ability_cost" in self.data:
            self._validate_non_negative_number("ability_cost")

        if "cooldowns" in self.data:
            cds = self._get("cooldowns")
            if not isinstance(cds, dict):
                raise ConfigurationError("Invalid type for 'cooldowns' in Combat. Expected dict")
            for action_name, cd_val in cds.items():
                if not isinstance(action_name, str) or not action_name.strip():
                    raise ConfigurationError("Cooldown action name must be a non-empty string")
                if isinstance(cd_val, bool) or not isinstance(cd_val, (int, float)) or cd_val < 0:
                    raise ConfigurationError(
                        f"Cooldown '{action_name}' in Combat must be a non-negative number, got {cd_val}"
                    )

    def get_crit_chance(self):
        return self._get("crit_chance")

    def get_crit_multiplier(self):
        return self._get("crit_multiplier")

    def get_dodge_chance(self):
        return self._get("dodge_chance")

    def get_base_damage(self):
        return self.get("base_damage", 10)

    def get_cooldowns(self):
        return self.get("cooldowns", {})

    def get_all(self):
        return self.data


class RealmsConfig(BaseConfig):
    KNOWN_SETTINGS = {
        "enemy_spawn_rate": "positive_number",
        "resource_abundance": "non_negative_number",
        "dark_energy": "bool",
        "mana_regen_multiplier": "non_negative_number",
        "aggression": "positive_number"
    }

    def __init__(self, data):
        super().__init__(data, "Realms")
        if len(self.data) == 0:
            raise ConfigurationError("Realms configuration must contain at least one realm")

        for realm_name, realm_info in self.data.items():
            if not isinstance(realm_name, str) or not realm_name.strip():
                raise ConfigurationError(
                    f"Realm name must be a non-empty string, got {realm_name!r}"
                )
            if not isinstance(realm_info, dict):
                raise ConfigurationError(
                    f"Realm '{realm_name}' configuration must be a dictionary, got {type(realm_info).__name__}"
                )
            if len(realm_info) == 0:
                raise ConfigurationError(
                    f"Realm '{realm_name}' configuration must not be empty"
                )
            self._validate_realm_settings(realm_name, realm_info)

    def _validate_realm_settings(self, realm_name, realm_info):
        for setting_key, val in realm_info.items():
            if not isinstance(setting_key, str) or not setting_key.strip():
                raise ConfigurationError(
                    f"Realm setting key in realm '{realm_name}' must be a non-empty string"
                )

            expected_rule = self.KNOWN_SETTINGS.get(setting_key)
            if expected_rule == "positive_number":
                if isinstance(val, bool) or not isinstance(val, (int, float)) or val <= 0:
                    raise ConfigurationError(
                        f"Setting '{setting_key}' in realm '{realm_name}' must be a positive number, got {val!r}"
                    )
            elif expected_rule == "non_negative_number":
                if isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0:
                    raise ConfigurationError(
                        f"Setting '{setting_key}' in realm '{realm_name}' must be a non-negative number, got {val!r}"
                    )
            elif expected_rule == "bool":
                if not isinstance(val, bool):
                    raise ConfigurationError(
                        f"Setting '{setting_key}' in realm '{realm_name}' must be a boolean, got {type(val).__name__}"
                    )
            else:
                # Custom / generic setting validation
                if isinstance(val, bool):
                    continue
                if isinstance(val, (int, float)):
                    if val < 0:
                        raise ConfigurationError(
                            f"Custom numeric setting '{setting_key}' in realm '{realm_name}' must be non-negative, got {val}"
                        )
                elif isinstance(val, str):
                    if not val.strip():
                        raise ConfigurationError(
                            f"Custom string setting '{setting_key}' in realm '{realm_name}' cannot be empty"
                        )
                else:
                    raise ConfigurationError(
                        f"Invalid type for setting '{setting_key}' in realm '{realm_name}'. "
                        f"Expected number, bool, or str, got {type(val).__name__}"
                    )

    def get_realms(self):
        return list(self.data.keys())

    def get_realm(self, realm_name):
        if realm_name not in self.data:
            raise ConfigurationError(f"Realm '{realm_name}' not found in Realms configuration")
        return self.data[realm_name]

    def get_modifier(self, realm_name, modifier_name, default=None):
        realm = self.get_realm(realm_name)
        return realm.get(modifier_name, default)

    def has_realm(self, realm_name):
        return realm_name in self.data


class PlayerConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Player")
        self._validate_required(["classes"])
        classes = self._get("classes")
        if not isinstance(classes, dict) or len(classes) == 0:
            raise ConfigurationError("Invalid type or empty 'classes' in Player. Expected non-empty dict")
        for cls_name, cls_info in classes.items():
            if not isinstance(cls_name, str) or not cls_name.strip():
                raise ConfigurationError("Player class name must be a non-empty string")
            if not isinstance(cls_info, dict):
                raise ConfigurationError(f"Class '{cls_name}' configuration must be a dictionary")
            if "stats" not in cls_info or not isinstance(cls_info["stats"], dict) or len(cls_info["stats"]) == 0:
                raise ConfigurationError(f"Missing or invalid 'stats' for class '{cls_name}'")
            stats = cls_info["stats"]
            for stat_name, stat_val in stats.items():
                if not isinstance(stat_name, str) or not stat_name.strip():
                    raise ConfigurationError(f"Stat name in class '{cls_name}' must be a non-empty string")
                if stat_name == "health":
                    if isinstance(stat_val, bool) or not isinstance(stat_val, (int, float)) or stat_val <= 0:
                        raise ConfigurationError(
                            f"Stat 'health' for class '{cls_name}' must be a positive number, got {stat_val!r}"
                        )
                else:
                    if isinstance(stat_val, bool) or not isinstance(stat_val, (int, float)) or stat_val < 0:
                        raise ConfigurationError(
                            f"Stat '{stat_name}' for class '{cls_name}' must be a non-negative number, got {stat_val!r}"
                        )

    def get_classes(self):
        return list(self._get("classes").keys())

    def get_player_stats(self, class_name):
        classes = self._get("classes")
        if class_name not in classes:
            raise ConfigurationError(f"Class '{class_name}' not found in Player configuration")
        return classes[class_name]["stats"]


class EnemyConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Enemy")
        self._validate_required(["base_health", "base_damage"])
        self._validate_positive_number("base_health")
        self._validate_non_negative_number("base_damage")

        if "scaling" in self.data:
            scaling = self._get("scaling")
            if not isinstance(scaling, dict):
                raise ConfigurationError("Invalid type for 'scaling' in Enemy. Expected dict")
            for k in ("health_per_level", "damage_per_level"):
                if k in scaling:
                    val = scaling[k]
                    if isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0:
                        raise ConfigurationError(f"Enemy scaling '{k}' must be a non-negative number")

    def get_base_stats(self):
        return {
            "health": self._get("base_health"),
            "damage": self._get("base_damage")
        }

    def get_scaling(self):
        return self.get("scaling", {})

    def calculate_stats(self, level=1):
        if isinstance(level, bool) or not isinstance(level, int) or level < 1:
            raise ValueError(f"Level must be a positive integer >= 1, got {level}")
        base = self.get_base_stats()
        scaling = self.get_scaling()
        health_bonus = (level - 1) * scaling.get("health_per_level", 0)
        damage_bonus = (level - 1) * scaling.get("damage_per_level", 0)
        return {
            "health": base["health"] + health_bonus,
            "damage": base["damage"] + damage_bonus
        }


class AIConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "AI")
        self._validate_required(["aggression", "reaction_time", "pathfinding"])
        self._validate_probability("aggression")
        self._validate_non_negative_number("reaction_time")
        self._validate_non_empty_str("pathfinding")

        if "retreat_threshold" in self.data:
            self._validate_probability("retreat_threshold")
        if "aggression_threshold" in self.data:
            self._validate_probability("aggression_threshold")

    def get_aggression(self):
        return self._get("aggression")

    def get_reaction_time(self):
        return self._get("reaction_time")

    def get_pathfinding(self):
        return self._get("pathfinding")

    def get_retreat_threshold(self):
        return self.get("retreat_threshold", 0.3)

    def get_aggression_threshold(self):
        return self.get("aggression_threshold", 0.5)


class ControlsConfig(BaseConfig):
    REQUIRED_CONTROLS = ["move_up", "move_down", "move_left", "move_right", "attack", "ability"]

    def __init__(self, data):
        super().__init__(data, "Controls")
        self._validate_required(self.REQUIRED_CONTROLS)

        for action, binding in self.data.items():
            if not isinstance(action, str) or not action.strip():
                raise ConfigurationError(f"Control action name must be a non-empty string, got {action!r}")
            self._validate_binding(action, binding)

    def _validate_binding(self, action, binding):
        if isinstance(binding, bool):
            raise ConfigurationError(
                f"Invalid binding for '{action}' in Controls. Expected string or list of strings, got bool"
            )
        if isinstance(binding, str):
            if not binding.strip():
                raise ConfigurationError(
                    f"Binding for '{action}' in Controls cannot be an empty string"
                )
            return
        if isinstance(binding, list):
            if len(binding) == 0:
                raise ConfigurationError(
                    f"Binding list for '{action}' in Controls cannot be empty"
                )
            for item in binding:
                if isinstance(item, bool) or not isinstance(item, str) or not item.strip():
                    raise ConfigurationError(
                        f"Binding list item for '{action}' in Controls must be a non-empty string, got {item!r}"
                    )
            return
        raise ConfigurationError(
            f"Invalid binding type for '{action}' in Controls. Expected string or list of strings, got {type(binding).__name__}"
        )

    def get_mapping(self, action):
        return self._get(action)

    def get_bindings(self, action):
        val = self._get(action)
        if isinstance(val, str):
            return [val]
        return list(val)

    def get_all_controls(self):
        return dict(self.data)

    def matches_action(self, action, user_input):
        if not user_input or not isinstance(user_input, str):
            return False
        clean_input = user_input.strip().upper()
        if clean_input == action.upper():
            return True
        bindings = self.get_bindings(action)
        return any(clean_input == b.strip().upper() for b in bindings)

    def resolve_action(self, user_input):
        if not user_input or not isinstance(user_input, str):
            return None
        clean_input = user_input.strip()
        lower_input = clean_input.lower()
        if lower_input in ("light", "heavy", "ability", "heal", "attack"):
            return lower_input
        for action in self.REQUIRED_CONTROLS:
            if self.matches_action(action, user_input):
                return action
        return None


class SaveConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Save")
        self._validate_required(["autosave_interval", "max_save_slots"])
        self._validate_positive_int("autosave_interval")
        self._validate_positive_int("max_save_slots")

    def get_autosave_interval(self):
        return self._get("autosave_interval")

    def get_max_save_slots(self):
        return self._get("max_save_slots")


class MetaConfig(BaseConfig):
    def __init__(self, data):
        super().__init__(data, "Meta")
        if "author" in self.data:
            self._validate_type("author", str)
        if "created" in self.data:
            self._validate_type("created", str)

    def get_author(self):
        return self.get("author", "Unknown")

    def get_created_date(self):
        return self.get("created", "")


class Config:
    REQUIRED_SECTIONS = [
        "game",
        "display",
        "audio",
        "gameplay",
        "combat",
        "realms",
        "player",
        "enemy",
        "ai",
        "controls",
        "save"
    ]

    # Nested class aliases for backwards compatibility
    BaseConfig = BaseConfig
    GameConfig = GameConfig
    DisplayConfig = DisplayConfig
    AudioConfig = AudioConfig
    GameplayConfig = GameplayConfig
    CombatConfig = CombatConfig
    RealmsConfig = RealmsConfig
    PlayerConfig = PlayerConfig
    EnemyConfig = EnemyConfig
    AIConfig = AIConfig
    ControlsConfig = ControlsConfig
    SaveConfig = SaveConfig
    MetaConfig = MetaConfig

    def __init__(self, data):
        if not isinstance(data, dict):
            raise ConfigurationError(
                f"Configuration data must be a dictionary, got {type(data).__name__}"
            )

        self.data = data

        # Check required top-level sections
        for section in self.REQUIRED_SECTIONS:
            if section not in data:
                raise ConfigurationError(f"Missing required top-level section: '{section}'")

        self.game = self.GameConfig(data["game"])
        self.display = self.DisplayConfig(data["display"])
        self.audio = self.AudioConfig(data["audio"])
        self.gameplay = self.GameplayConfig(data["gameplay"])
        self.combat = self.CombatConfig(data["combat"])
        self.realms = self.RealmsConfig(data["realms"])
        self.player = self.PlayerConfig(data["player"])
        self.enemy = self.EnemyConfig(data["enemy"])
        self.ai = self.AIConfig(data["ai"])
        self.controls = self.ControlsConfig(data["controls"])
        self.save = self.SaveConfig(data["save"])
        self.meta = self.MetaConfig(data.get("meta", {}))

    def get_section(self, section_name, default=None):
        return self.data.get(section_name, default)

    @classmethod
    def from_file(cls, path):
        path = Path(path)
        if not path.is_file():
            raise ConfigurationError(f"Configuration file not found: {path}")

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Malformed JSON in configuration file '{path}': {e}") from e
        except OSError as e:
            raise ConfigurationError(f"Error reading configuration file '{path}': {e}") from e

        return cls(data)


def load_config(path=None):
    if path is None:
        path = Path(__file__).parent / "configuration.json"
    return Config.from_file(path)


if __name__ == "__main__":
    config = load_config()
    print(f"Loaded configuration for {config.game.get_title()} v{config.game.get_version()}")
