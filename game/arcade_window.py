import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import arcade
from config.configuration_loader import load_config

config = load_config(ROOT / "config" / "configuration.json")

class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(
            config.display.get_width(),
            config.display.get_height(),
            config.game.get_title(),
            resizable=True,
        )

        self.background_color = arcade.color.DARK_SKY_BLUE

    def on_draw(self):
        self.clear()

def main():
    GameWindow()
    arcade.run()

if __name__ == "__main__":
    main()