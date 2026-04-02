"""equinox room

A mysterious room filled with posters aligned perfectly. The player must inspect
the posters to discover a hidden locker, then unlock it using the correct code.

Items available:
- Clue '_ _ _ 9 _' (from the hidden locker) needed in the front desk office final room

Player objectives:
- Inspect posters 1, 2, and 3 to reveal hidden locker
- Unlock locker using code 'eq666'
- Collect the clue
- Exit to the corridor
"""
from utils.score_manager import add_penalty
from utils.utils import (
    get_state,
    have_item,
    add_item,
    clear_screen,
    handle_basic_help,
    handle_basic_commands,
)
from utils.room_state_manager import (
    set_room_visited,
    set_room_completed,
)


def enter_equinox_room():
    """Enter the Equinox Room and handle player interactions within this room.
    """
    state = get_state()
    if have_item("_ _ _ 9 _ (Equinox Room)"):
        print("\n🌗 You enter the Equinox Room again.")
        print(
            "The posters are still on the wall, but you’ve already opened the locker and claimed the clue."
        )
        print("There’s nothing more to do here.")
        print("- Possible exits: corridor")
        return "Corridor"

    # Initial room description
    clear_screen()
    print("🌗You enter the equinox room.")
    print("There are two rows of poster facing each other perfectly")
    print("A chill runs down your spine seeing the posters perfectly aligned.")

    def handle_look():
        """Describe the current state of the room and available actions"""
        print("\nYou look around the equinox student society room.")
        room_state = state["room_state"].setdefault("Equinox Room", "False")
        if have_item("_ _ _ 9 _ (Equinox Room)"):
            print("The locker is open. A slip of paper inside reads: '_ _ _ 9 _'.")
        elif room_state == "True":
            print("Poster 3 has been moved aside, revealing a hidden locker.")
            print("You need to use a code to open the locker.")
        else:
            print("Three posters catch your attention:")
            print("1 A poster of a solar system.")
            print("2 A poster of a band playing music, with faded autographs.")
            print("3 A poster of an eclipse, the moon covering the sun.")
        print("- Possible exits: corridor")

    def handle_inspect(item):
        """Handle the inspection of multiple posters

        Args:
            item: The item (poster) the player wants to inspect
        """
        room_state = state["room_state"].setdefault("Equinox Room", "False")
        print(room_state)
        if item == "poster 1":
            print(
                "\n🖼️ You inspect Poster 1. It's a beautiful diagram of the solar system."
            )
            print("The planets are aligned, but nothing else stands out.")
        elif item == "poster 2":
            print(
                "\n🖼️ You inspect Poster 2. It's a poster of an old band. The signatures are smudged."
            )
            print("You hum a tune but find nothing useful.")
        elif item == "poster 3":
            if room_state == "False":
                print("\n🖼️ You carefully inspect Poster 3...")
                print(
                    "Something feels off. You tug at the corner, and the poster swings open!"
                )
                print("Behind it, you discover a hidden locker with a keypad.")
                state["room_state"]["Equinox Room"] = "True"
            else:
                print("Poster 3 already reveals the locker behind it.")
        else:
            print(
                "❌ That poster doesn't exist. Choose 'poster 1', 'poster 2', or 'poster 3'."
            )

    def handle_unlock(code):
        """Attempt to unlock the locker using a code

        Args:
            code: The code entered by the player
        """
        room_state = state["room_state"].setdefault("Equinox Room", "False")

        if room_state == "False":
            print(
                "❌ You don’t see any locker to unlock. Maybe check the posters first."
            )
        elif have_item("_ _ _ 9 _ (Equinox Room)"):
            print("The locker is already open. You already have the clue '_ _ _ 9 _'.")
        elif code == "eq666":
            print("✅ The locker clicks open!")
            print("Inside you find a small note with the number '_ _ _ 9 _'.")
            state["room_state"]["Equinox Room Locker"] = "True"
            set_room_visited("Equinox Room")
        else:
            print("❌ The code doesn’t work. The locker stays locked.")
            add_penalty(100, get_state())

    def handle_go(destination):
        """Handle the 'go' command to go back to corridor or the previous room.

        Args:
            destination: The room where we want to navigate to
        """
        if destination in ["corridor", "back"]:
            if have_item("_ _ _ 9 _ (Equinox Room)"):
                set_room_completed("Equinox Room")
            print("🚪 You leave the Equinox Room and return to the corridor.")
            return "Corridor"
        else:
            print(f"❌ You can't go to '{destination}' from here.")
            return None

    def handle_help():
        """Display available commands and hints for the Equinox Room."""
        handle_basic_help()
        print(
            "- inspect poster <1/2/3> : Take a closer look at the posters on the wall."
        )
        room_state = state["room_state"].setdefault("Equinox Room", "False")
        locker_unlocked = state["room_state"].setdefault("Equinox Room Locker", "False")

        if room_state == "True" and not have_item("_ _ _ 9 _ (Equinox Room)"):
            print(
                "- unlock <code>          : Try to unlock the hidden locker with a code."
            )
        if locker_unlocked == "True" and not have_item("_ _ _ 9 _ (Equinox Room)"):
            print("- take code          : Take the code and put it in your inventory.")

    def handle_take(item):
        """Handle the 'take' command, allowing players to pick up items after solving the puzzle."""
        locker_unlocked = state["room_state"].setdefault("Equinox Room Locker", "False")

        if locker_unlocked == "False":
            print("❌ Nothing is available yet. Try unlocking the locker first.")
            return

        if item == "code":
            if have_item("_ _ _ 9 _ (Equinox Room)"):
                print("You already took the code.")
            else:
                print("📄 You take the code '_ _ _ 9 _' from the locker.")
                add_item("_ _ _ 9 _ (Equinox Room)")

                # Mark room as completed
                set_room_completed("Equinox Room")
                print(
                    "✅ You've collected everything from this room. It's now completed!"
                )
        else:
            print(f"There is no '{item}' here to take.")

    # Main command loop
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        # First handle basic commands via Utils
        handled = handle_basic_commands(command, handle_look, handle_help)
        if handled:
            continue
            # Custom room commands
        if command.startswith("inspect "):
            handle_inspect(command[8:].strip())
        elif command.startswith("unlock "):
            handle_unlock(command[7:].strip())
        elif command.startswith("take "):
            handle_take(command[5:].strip())
        elif command.startswith("go "):
            result = handle_go(command[3:].strip())
            if result:
                return result
        else:
            print("❓ Unknown command. Type '?' to see available commands.")
