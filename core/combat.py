import random


class CombatSystem:
    def __init__(self, combat_config):
        self.combat_config = combat_config

    def _get_setting(self, key, default=0.0):
        if hasattr(self.combat_config, key):
            val = getattr(self.combat_config, key)
            return val() if callable(val) else val
        if hasattr(self.combat_config, "__getitem__"):
            try:
                return self.combat_config[key]
            except (KeyError, ValueError):
                pass
        if hasattr(self.combat_config, "get"):
            return self.combat_config.get(key, default)
        return default

    def resolve_attack(self, attacker, defender, action="attack"):
        # --- ACTION LOGIC ---
        if action == "light" and hasattr(attacker, "light_attack"):
            damage = attacker.light_attack()
        elif action == "heavy" and hasattr(attacker, "heavy_attack"):
            damage = attacker.heavy_attack()
        elif action == "ability" and hasattr(attacker, "use_ability"):
            damage = attacker.use_ability()
        else:
            damage = attacker.attack()

        if damage <= 0:
            return

        # --- DODGE ---
        dodge_chance = self._get_setting("dodge_chance", 0.0)
        if random.random() < dodge_chance:
            print(f"{defender.__class__.__name__} dodged the attack!")
            return

        # --- CRITICAL HIT ---
        crit_chance = self._get_setting("crit_chance", 0.0)
        crit_multiplier = self._get_setting("crit_multiplier", 1.0)
        if random.random() < crit_chance:
            damage *= crit_multiplier
            print("Critical hit!")

        damage = int(damage)

        defender.take_damage(damage)

        print(f"{attacker.__class__.__name__} uses {action} -> {damage} damage")
        print(f"{defender.__class__.__name__} health: {defender.health}")
