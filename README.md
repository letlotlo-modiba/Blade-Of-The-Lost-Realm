# 🗡️ Blade of the Lost Realm

Blade of the Lost Realm is a story-driven RPG set in the fractured world of Elarion, where four realms exist in unstable balance. The game blends immersive lore, exploration, and strategic turn-based gameplay centered around a legendary artifact — the Eclipsestar.

---

## 🌑 Lore & Overview

Centuries ago, the Eclipsestar maintained balance between four chaotic realms:
* **The Mortal Realm** — Balanced natural laws and mortal civilizations.
* **The Shadow Realm** — Shrouded in dark energy and dangerous apparitions.
* **The Astral Realm** — Infused with rich magical currents and mana regeneration.
* **The Beast Realm** — Primal wilderness ruled by fierce, aggressive predators.

After a catastrophic event known as **The Sundering**, the blade was shattered and the realms began colliding. As a chosen warrior, you must restore the balance or reshape the fate of the realms entirely.

---

## 🏗️ Project Architecture

```
Blade-Of-The-Lost-Realm/
│
├── config/                      # Configuration system
│   ├── __init__.py              # Package exports (Config, ConfigurationError, load_config)
│   ├── configuration.json       # Central JSON configuration
│   └── configuration_loader.py  # Strongly typed loaders & schema validators
│
├── core/                        # Core gameplay domain logic
│   ├── entity.py                # Base Entity model (health, damage handling)
│   ├── player.py                # Player class (classes, stats, cooldowns, abilities, healing)
│   ├── enemy.py                 # Enemy class (scaling stats, AI decision logic)
│   └── combat.py               # Combat system (attacks, crits, dodges, turns)
│
├── tests/                       # Automated test suite (56 tests)
│   ├── test_combat.py           # Combat system & mechanics tests
│   ├── test_config.py           # Configuration loading, validation & section tests
│   ├── test_enemy.py            # Enemy AI & scaling tests
│   ├── test_entity.py           # Base Entity lifecycle tests
│   └── test_player.py           # Player actions, mana, & cooldown tests
│
├── main.py                      # Application entry point & interactive combat loop
├── pytest.ini                   # Pytest test discovery & PYTHONPATH configuration
├── .gitignore                   # Version control exclusion rules
├── LICENSE                      # MIT License
└── README.md                    # Project documentation
```

> **Planned Directories (Future Milestones):**
> * `assets/` — Graphical textures, sprites, audio effects, and music.
> * `docs/` — Expanded world lore, API references, and design documents.
> * `saves/` — Serialized game save slots and autosaves.

---

## ⚙️ Configuration System

The project uses a centralized, validated JSON configuration architecture (`config/configuration.json`). All settings are parsed and validated through dedicated, typed configuration classes in `config/configuration_loader.py`.

### Available Configuration Sections
* **`game`** — Metadata, game title, version string, debug flags, and language.
* **`display`** — Screen resolution (`width` x `height`), fullscreen mode, FPS limit, and VSync.
* **`audio`** — Normalized volumes (`master_volume`, `music_volume`, `effects_volume`) and mute toggle.
* **`gameplay`** — Default base stats, maximum player level, difficulty tier, and autosave flag.
* **`combat`** — Base damage, critical hit chance & multiplier, dodge chance, and ability cooldowns.
* **`realms`** — Realm-specific attributes (enemy spawn rates, mana regeneration, aggression modifiers).
* **`player`** — Class archetypes (e.g., Warrior, Mage) with base attributes (health, mana, strength, intelligence).
* **`enemy`** — Base monster health, base damage, and per-level scaling parameters.
* **`ai`** — Aggression rating, reaction speed, pathfinding algorithm, retreat threshold, and attack threshold.
* **`controls`** — Keybinding mappings for movement, attacks, and abilities.
* **`save`** — Autosave frequency interval (seconds) and maximum save slots.
* **`meta`** — Author information and build creation date.

### Validation & Error Handling
* **Type Safety:** Validates all required keys, data types, and rejects booleans masquerading as numbers.
* **Sensible Ranges:** Enforces probability limits ($[0.0, 1.0]$ for crit/dodge/aggression/volume), positive integers for display resolutions, and non-negative cooldown values.
* **Safe Loading:** Provides `load_config(path)` and `Config.from_file(path)` with descriptive `ConfigurationError` messages for missing files or malformed JSON.

---

## 🚀 Getting Started

### Prerequisites
* **Python 3.10+**
* **Git**

### Installation
Clone the repository and enter the directory:
```bash
git clone https://github.com/your-username/blade-of-the-lost-realm.git
cd Blade-Of-The-Lost-Realm
```

### Running the Game
Launch the interactive turn-based combat loop:
```bash
python3 main.py
```

### Running Tests
Execute the full test suite using `pytest`:
```bash
pytest
```
Or run with test verbosity:
```bash
pytest -v
```
Alternatively, using the standard Python test runner:
```bash
python3 -m unittest discover tests
```

---

## 📌 Feature Roadmap & Status

| Feature | Status | Description |
| :--- | :---: | :--- |
| **Central JSON Configuration** | ✅ Completed | Fully schema-validated, modular configuration with custom error handling. |
| **Typed Configuration Loader** | ✅ Completed | Object-oriented accessors for all 11 configuration sections. |
| **Configurable Gameplay Systems** | ✅ Completed | Combat cooldowns, ability costs, and AI thresholds read from configuration. |
| **Core Combat Foundation** | ✅ Completed | Turn-based mechanics with light attacks, heavy attacks, abilities, crits, and dodges. |
| **Automated Testing Suite** | ✅ Completed | 56 automated unit and integration tests passing. |
| **Multi-Realm World Traversal** | ⏳ Planned | Realm transitioning and dynamic world modifier integration. |
| **Persistent Save/Load System** | ⏳ Planned | Slot-based serialization and autosave management. |
| **Visual & Audio Engine** | ⏳ Planned | Integration with a 2D/3D graphics engine (e.g. Pygame / Arcade / Godot). |

---

## 🤝 Contributing
Contributions, suggestions, and feedback are welcome! Please open an issue or submit a pull request.

## 📜 License
This project is licensed under the [MIT License](LICENSE).

## ✨ Author
**Letlotlo Modiba**
