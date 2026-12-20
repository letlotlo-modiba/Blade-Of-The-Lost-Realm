from core.entity import Entity


class Enemy(Entity):
    DEFAULT_RETREAT_THRESHOLD = 0.3
    DEFAULT_AGGRESSION_THRESHOLD = 0.5

    def __init__(self, stats, ai_config):
        super().__init__(stats["health"])

        self.damage = stats.get("damage", 0)
        self.aggression = ai_config.get_aggression()
        self.reaction_time = ai_config.get_reaction_time()

        if hasattr(ai_config, "get_retreat_threshold"):
            self.retreat_threshold = ai_config.get_retreat_threshold()
        else:
            self.retreat_threshold = getattr(ai_config, "retreat_threshold", self.DEFAULT_RETREAT_THRESHOLD)

        if hasattr(ai_config, "get_aggression_threshold"):
            self.aggression_threshold = ai_config.get_aggression_threshold()
        else:
            self.aggression_threshold = getattr(ai_config, "aggression_threshold", self.DEFAULT_AGGRESSION_THRESHOLD)

    def attack(self):
        return self.damage

    def decide_action(self):
        if self.health < self.max_health * self.retreat_threshold:
            return "retreat"
        elif self.aggression > self.aggression_threshold:
            return "attack"
        else:
            return "wait"
