from core.entity import Entity


class Player(Entity):
    DEFAULT_COOLDOWNS = {
        "light": 1,
        "heavy": 2,
        "ability": 3
    }
    DEFAULT_ABILITY_COST = 10

    def __init__(self, stats, combat_config=None):
        super().__init__(stats["health"])

        self.max_mana = stats.get("mana", 0)
        self.mana = self.max_mana

        self.strength = stats.get("strength", 0)
        self.intelligence = stats.get("intelligence", 0)
        self.cooldowns = {
            "light": 0,
            "heavy": 0,
            "ability": 0
        }

        self.cooldown_durations = dict(self.DEFAULT_COOLDOWNS)
        self.ability_cost = self.DEFAULT_ABILITY_COST

        if combat_config is not None:
            cfg = combat_config.get_all() if hasattr(combat_config, "get_all") else combat_config
            if isinstance(cfg, dict):
                custom_cds = cfg.get("cooldowns", {})
                for action_name in self.cooldown_durations:
                    if action_name in custom_cds:
                        cd_val = int(custom_cds[action_name])
                        self.cooldown_durations[action_name] = max(1, cd_val)
                if "ability_cost" in cfg:
                    self.ability_cost = int(cfg["ability_cost"])

    # --- HEAL ---
    def heal(self, amount):
        if amount < 0:
            raise ValueError("Heal cannot be negative")
        if not self.alive:
            return

        self.health = min(self.max_health, self.health + amount)

    # --- COOLDOWN HANDLING ---
    def reduce_cooldowns(self):
        for key in self.cooldowns:
            if self.cooldowns[key] > 0:
                self.cooldowns[key] -= 1

    def is_on_cooldown(self, action):
        return self.cooldowns.get(action, 0) > 0

    # --- ATTACK ---
    def attack(self):
        return self.strength

    # --- ATTACK/ABILITY METHODS ---
    def light_attack(self):
        if self.is_on_cooldown("light"):
            print("Light attack is on cooldown!")
            return 0

        self.cooldowns["light"] = self.cooldown_durations["light"]
        return int(self.strength * 0.8)

    def heavy_attack(self):
        if self.is_on_cooldown("heavy"):
            print("Heavy attack is on cooldown!")
            return 0

        self.cooldowns["heavy"] = self.cooldown_durations["heavy"]
        return int(self.strength * 1.5)

    def use_ability(self):
        if self.is_on_cooldown("ability"):
            print("Ability is on cooldown!")
            return 0

        if self.mana < self.ability_cost:
            print("Not enough mana!")
            return 0

        self.mana -= self.ability_cost
        self.cooldowns["ability"] = self.cooldown_durations["ability"]
        return int(self.intelligence * 2)
