"""Front Desk Office

This is the final room in the game. The player enters an office with
a locked cabinet and open window. The goal is to unlock the cabinet, retrieve a parachute,
wear it and jump out of the window to escape and win the game.

Items available:
- Parachute (Front Desk Office)

Player objectives:
- Unlock the cabinet using codes from previous rooms
- Take the parachute
- Wear the parachute
- Jump out the window to complete game
"""
from utils.score_manager import add_penalty, handle_status, save_score
from utils.utils import (
    get_state,
    have_item,
    add_item,
    handle_basic_help,
    handle_basic_commands, clear_screen, save_game,
)

from utils.room_state_manager import (
    set_room_completed,
    set_room_visited,
)

OUTRO_MESSAGE = """

As the window clicks open, the echo of your footsteps fades down the empty corridor...
The maze lies silent once more — its puzzles solved, its secrets uncovered.

-----------------------------------------

Title: A-Maze-ing Delft!
Developed by: Project Group 6 

Tin Ngo Wu,
Lizzy Leummens, 
Adrians Doneckis, 
Raphael Vasilisin,
Aissa Zibha 

Supervisor: Renee Tentori/Claire Moore
Product Owner: Sam van Buuren

Made with: Python, SQLite, and teamwork.
© 2025 The Maze Team
"""

def enter_front_desk_office():
    """Enter the Front Desk Office and handle player interactions within this room.

    The room contains a locked cabinet and an open window. The player must unlock the cabinet,
    retrieve and wear the parachute and jump out the window to win the game.
    """
    state = get_state()
    room_state = state["room_state"].setdefault("Front Desk Office", "False")

    if room_state == "Completed":
        clear_screen()
        print("You've already escaped the maze!")
        print("🎉 You've already completed the game previously.")
        print(OUTRO_MESSAGE)
        exit()
    print("🏢 You enter the Front Desk Office.")
    print("The room is dimly lit. A large window is open which lets through a gush of wind.")
    print("A locked cabinet sits in the corner. You sense this is your finale challenge.")
    set_room_visited("Front Desk Office")

    def handle_look():
        """Describe the current state of the room and available actions"""
        parachute_worn = state["room_state"].setdefault("Parachute Worn", "False")
        room_state = state["room_state"].setdefault("Front Desk Office", "False")
        if room_state == "False":
            print("\nYou see a locked cabinet with a keypad, it appears to need 5 digits.")
        elif room_state == "True" and not have_item("Parachute (Front Desk Office)"):
            print("\nThe cabinet is open. Inside you see a folded parachute.")
        elif have_item("Parachute (Front Desk Office)") and parachute_worn == "False":
            print("\nYou have the parachute in your inventory. The window is wide open.")
        elif parachute_worn == "True":
            print("\nYou're wearing the parachute. The window calls to you...")
        print("- Possible exits: jump")

    def handle_help():
        """Display available commands and hints for the Front Desk Office."""
        parachute_worn = state["room_state"].setdefault("Parachute Worn", "False")
        room_state = state["room_state"].setdefault("Front Desk Office", "False")
        handle_basic_help()
        if room_state == "False":
            print("- unlock <code>        : Try to unlock the cabinet.")
        elif room_state == "True" and not have_item("Parachute (Front Desk Office)"):
            print("- take parachute       : Pick up the parachute.")
        if have_item("Parachute (Front Desk Office)") and parachute_worn == "False":
            print("- wear parachute       : Put on the parachute.")
        print("- jump                 : Jump out the window.")

    def handle_unlock(code):
        """Attempt to unlock the cabinet using a code.

        Args:
            code: The code entered by the player
        """
        if room_state == "True":
            print("✅ The cabinet is already open.")
        elif code == "50996":
            print("✅ The cabinet clicks open, revealing a parachute inside.")
            state["room_state"]["Front Desk Office"] = "True"
        else:
            print("❌ Incorrect code. Try again.")

    def handle_take(item):
        """Handle the 'take' command to pick up the parachute.

        Args:
            item: The item the player wants to take
        """
        room_state = state["room_state"].setdefault("Front Desk Office", "False")
        if item == "parachute":
            if room_state == "False":
                print("❌ The cabinet is still locked.")
            elif have_item("Parachute (Front Desk Office)"):
                print("You already have the parachute.")
            else:
                print("🎒 You take the parachute and add it to your inventory.")
                add_item("Parachute (Front Desk Office)")
        else:
            print(f"There is no '{item}' here to take.")

    def handle_wear(item):
        """Handle the 'wear' command to equip the parachute.

        Args:
            item: The item the player wants to wear.
        """
        parachute_worn = state["room_state"].setdefault("Parachute Worn", "False")
        if item != "parachute":
            print("You can't wear that.")
        elif not have_item("Parachute (Front Desk Office)"):
            print("You don't have a parachute to wear.")
        elif parachute_worn == "True":
            print("You're already wearing the parachute.")
        else:
            print("🪂 You strap on the parachute tightly.")
            state["room_state"]["Parachute Worn"] = "True"

    def handle_jump():
        """Handle the 'jump' command to escape or end the game."""
        parachute_worn = state["room_state"].setdefault("Parachute Worn", "False")
        if parachute_worn == "True":
            clear_screen()
            print("\n🪂 You leap through the window and glide safely to the ground.")
            print("🎉 Congratulations! You've escaped the School Maze and won the game!")
            state["room_state"]["Front Desk Office"] = "Completed"
            set_room_completed("Front Desk Office")
            save_game()
            save_score(state)
            handle_status(state)
            print(OUTRO_MESSAGE)
            exit()
        else:
            print("\n💥 You jump without a parachute...")
            print("🪦 You fall to your doom and end up back in corridor.")
            print("😵 You lose 500 points for your reckless decision.")
            add_penalty(500, get_state())
            state["current_room"] = "Corridor"
            save_game()
            save_score(state)
            return "Corridor"

    def handle_go(destination):
        """Handle the 'go' command to go back to corridor or the previous room.

        Args:
            destination: The room where we want to navigate to
        """
        if destination in ["corridor", "back"]:
            print("🚪 You leave the Front Desk Office and return to the corridor.")
            return "Corridor"
        else:
            print(f"❌ You can't go to '{destination}' from here.")
            return None

    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue
        elif command.startswith("unlock "):
            handle_unlock(command[7:].strip())
        elif command.startswith("take "):
            handle_take(command[5:].strip())
        elif command.startswith("wear "):
            handle_wear(command[5:].strip())
        elif command.startswith("go "):
            result = handle_go(command[3:].strip())
            if result:
                return result
        elif command == "jump":
            result = handle_jump()
            if result:
                return result
        else:
            print("❓ Unknown command. Type '?' to see available commands.")
