from simple_term_menu import TerminalMenu
from .generator import MazeGenerator
from .display_maze import WallColor
from .output import output
import sys
import importlib
import os


def change_config() -> None:
    """Modifie le fichier config.txt avec les nouvelles valeurs"""
    WIDTH = input("WIDTH=")
    HEIGHT = input("HEIGHT=")
    ENTRY = input("ENTRY=")
    EXIT = input("EXIT=")
    OUTPUT_FILE = input("OUTPUT_FILE=")
    PERFECT = input("PERFECT=")

    with open("config.txt", "w") as config:
        config.write(
            f"WIDTH={WIDTH}\n"
            f"HEIGHT={HEIGHT}\n"
            f"ENTRY={ENTRY}\n"
            f"EXIT={EXIT}\n"
            f"OUTPUT_FILE={OUTPUT_FILE}\n"
            f"PERFECT={PERFECT}"
        )


def interface() -> None:
    """Main menu with handling loop"""
    seed = None

    while True:  # Main menu
        main_options = ["🧩 Generate Maze", "⚙️ Change Config", "➜ Quit"]
        main_menu = TerminalMenu(main_options, title="\n=== Main Menu ===")
        main_index = main_menu.show()

        # Quit program
        if main_index == 2 or main_index is None:
            os.system("clear")
            print("Goodbye! 👋")
            sys.exit(0)

        # Generate labyrinth
        elif main_index == 0:
            while True:
                color_options = [
                    "BLUE",
                    "RED",
                    "GREEN",
                    "CYAN",
                    "YELLOW",
                    "WHITE",
                    "⬅️ Return",
                ]
                color_menu = TerminalMenu(
                    color_options, title="=== Choose walls color ==="
                )
                color_index = color_menu.show()

                if color_index == (len(color_options) - 1
                                   or color_index is None):
                    break

                config = MazeGenerator.take_config()
                if not config:
                    print("\n❌ Error in the config.")
                    break

                try:
                    metadata = config.run(seed)
                    if not metadata:
                        print("\n❌ Failed generate maze.")
                        break

                    display = metadata["display"]

                    while True:
                        display.change_color(
                            WallColor[color_options[color_index].upper()]
                        )
                        os.system("clear")
                        if not metadata["logo"]:
                            print("⚠️  Maze to small to display the logo\n")
                        display.render_maze()

                        path_options = [
                            "✨ Resolver",
                            "🔄 Rerender",
                            "🌱 Seed",
                            "📝 Show Output",
                            "⬅️ Return",
                        ]
                        path_menu = TerminalMenu(
                            path_options, title="=== Settings Maze ==="
                        )
                        path_index = path_menu.show()

                        if path_index == 0:
                            display.animate_path()
                            break

                        elif path_index == 1:
                            break

                        elif path_index == 2:
                            seed = input("Seed: ")
                            break

                        elif path_index == 3:
                            output(metadata)
                            continue

                        elif path_index == 4:
                            break

                except Exception as e:
                    print(f"\n❌ Error: {e}")
                    print("Return to main menu...")
                    break

        # Change config
        elif main_index == 1:
            config_options = ["📝 config.txt", "⬅️ Return"]
            config_menu = TerminalMenu(
                config_options,
                title="\n=== Config Menu ==="
                )
            config_index = config_menu.show()

            if config_index == 0:
                print("New config:\n")
                change_config()

                try:
                    current_module = sys.modules[__name__]
                    importlib.reload(current_module)
                    print("\n✅ Config update. Restarting of the program...")
                    os.execl(sys.executable, sys.executable, *sys.argv)
                except Exception as e:
                    print(f"\n⚠️ Error while recharging: {e}")
                    print("Please restart manualy.")
                    sys.exit(1)
            else:
                break
