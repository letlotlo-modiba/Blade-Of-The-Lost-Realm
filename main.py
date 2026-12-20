from pathlib import Path
from core.player import Player
from core.enemy import Enemy
from core.combat import CombatSystem
from config.configuration_loader import load_config

# Load configuration
config_path = Path(__file__).parent / "config" / "configuration.json"
configuration = load_config(config_path)

# Display game header with loaded configuration info
print(f"=== {configuration.game.get_title()} (v{configuration.game.get_version()}) ===")
if configuration.game.is_debug():
    print("[Debug mode enabled]")
print(f"Resolution: {configuration.display.get_width()}x{configuration.display.get_height()}")
print(f"Difficulty: {configuration.gameplay.get_difficulty().capitalize()}")
print(f"Realm: {configuration.realms.get_realms()[0].capitalize()}\n")

# Create Objects from configuration
player_stats = configuration.player.get_player_stats("warrior")
enemy_stats = configuration.enemy.get_base_stats()

player = Player(player_stats, combat_config=configuration.combat)
enemy = Enemy(enemy_stats, configuration.ai)

# Combat
combat = CombatSystem(configuration.combat)

# --- MAIN GAME LOOP ---
try:
    while player.is_alive() and enemy.is_alive():

        # Player turn
        print("\n--- Player Turn ---")
        action = input("Choose action (light/heavy/ability/heal): ").strip().lower()

        if action in ["light", "heavy", "ability"]:
            if player.is_on_cooldown(action):
                print(f"{action} is on cooldown!")
            elif action == "ability" and player.mana < player.ability_cost:
                print("Not enough mana!")
            else:
                combat.resolve_attack(player, enemy, action)

        elif action == "heal":
            heal_amount = configuration.gameplay.get_default_player_stats().get("health", 100) // 10
            player.heal(heal_amount)
            print(f"Player heals! Health: {player.health} ")

        else:
            print("Invalid action! Turn skipped.")

        player.reduce_cooldowns()

        if not enemy.is_alive():
            print("Enemy defeated!")
            break

        # Enemy turn
        print("\n--- Enemy Turn ---")
        action = enemy.decide_action()

        print(f"Enemy chooses to {action}")
        if action == "attack":
            combat.resolve_attack(enemy, player)

        elif action == "retreat":
            print("Enemy retreats")
            break

        elif action == "wait":
            print("Enemy hesitates...")

        else:
            print("Enemy waits...")

        if not player.is_alive():
            print("Player defeated!")
            break
except (KeyboardInterrupt, EOFError):
    print("\nGame session ended.")
