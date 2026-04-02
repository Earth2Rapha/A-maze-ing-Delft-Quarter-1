"""classroom 2015
Classroom where the player encounters a chalkboard puzzle. The player must solve
the multiplication problem to reveal hidden items and advance.

Items available:
- USB stick
- Login code '2450'

Player objectives:
- Solve the blackboard puzzle ("What is 7 * 6?")
- Collect the USB stick and the code
- Exit to the corridor when ready
"""
from utils.score_manager import add_penalty
from utils.utils import (
    handle_basic_help,
    handle_basic_commands,
    add_item,
    have_item,
    get_state,
)

from utils.room_state_manager import (
    set_room_visited,
    set_room_completed,
    set_room_locked,
)


def handle_look():
    """Handle the player's 'look' command, describing the room and its items.

    Behavior changes depending on puzzle progress and collected items.
    """
    room_state = get_state()["room_state"].setdefault("Classroom 2015 Puzzle", "False")
    # Case 1: everything already collected
    if (
        room_state == "True"
        and have_item("USB Stick (Classroom 2015)")
        and have_item("2450 (Classroom 2015)")
    ):
        print("\nYou glance around the room.")
        print("The room feels empty now. You've already collected everything useful.")
        print("- Possible exits: corridor")
        return

    # Case 2: puzzle solved but items still available
    if room_state == "True":
        print("\nYou glance around the room.")
        if not have_item("USB Stick (Classroom 2015)"):
            print("On the desk, you notice a small USB stick waiting to be picked up.")
        if not have_item("2450 (Classroom 2015)"):
            print(
                "On the blackboard, beneath the fading equation, "
                "a code is faintly written down: '2450'."
            )
        print("- Possible exits: corridor")
        return

    # Case 3: puzzle not yet solved (first look)
    print("\nYou take a careful look around the room.")
    print(
        "At the front of the class stands a dusty blackboard. Something is written on it in chalk."
    )
    print(
        "Desks are arranged in neat rows, though one chair is oddly turned toward the window."
    )
    print('"What is 7 * 6?" is scribbled faintly on the board')
    print("- Possible exits: corridor")


def handle_help():
    """Handles the players 'help' command, displaying available commands

    Includes hints depending on puzzle progress
    """
    handle_basic_help()
    room_state = get_state()["room_state"].setdefault("Classroom 2015 Puzzle", "False")
    if room_state == "False":
        print("- answer <number>     : Solve the blackboard puzzle.")
    if room_state == "True" and not have_item("USB Stick (Classroom 2015)"):
        print("- take usb            : Pick up the usb stick once it's revealed.")
    if room_state == "True" and not have_item("2450 (Classroom 2015)"):
        print("- take code           : Copy the login code from the blackboard. ")


def handle_take(item):
    """Handle the 'take' command, allowing players to pick up items after solving the puzzle."""
    room_state = get_state()["room_state"].setdefault("Classroom 2015 Puzzle", "")
    if room_state == "False":
        print(
            "❌ Nothing is available yet. Maybe solving the blackboard puzzle will reveal more."
        )
    elif item == "usb":
        if have_item("USB Stick (Classroom 2015)"):
            print("You already picked up the USB stick.")
        else:
            print(
                "💾 You take the USB stick from the desk and put it in your backpack."
            )
            add_item("USB Stick (Classroom 2015)")
    elif item == "code":
        if have_item("2450 (Classroom 2015)"):
            print("You already noted down the access code.")
        else:
            print(
                "📄 You carefully write down the access code '2450' from the blackboard."
            )
            add_item("2450 (Classroom 2015)")
    else:
        print(f"There is no '{item}' here to take.")

    # Check if both items are collected and mark room as completed
    if have_item("USB Stick (Classroom 2015)") and have_item("2450 (Classroom 2015)"):
        set_room_completed("Classroom 2015")
        print("✅ You've collected everything from this room. It's now completed!")

        # Unlock lab 2001 once classroom2015 is completed
        set_room_locked("Lab 2001", locked=False)
        print("🔓 A new room has been unlocked... Lab 2001 is now open!")


def handle_go(destination):
    """Handle the players movement between areas
    Args:
        destination (str): The destination the player wants to go ('corridor', 'back').

    Returns:
        str | None: Returns the destination if the move is valid, otherwise None.
    """
    if destination in ["corridor", "back"]:
        print("🚪 You open the door and step back into the corridor.")
        return "Corridor"
    else:
        print(f"❌ You can't go to '{destination}' from here.")
        return None


def handle_answer(answer):
    """Check the player's answer to the classroom puzzle.

    Args:
        answer (str): Player's answer to the puzzle question ('What is 7 * 6?').

    Returns:
        str | None: Returns "corridor" if the answer is incorrect, otherwise None.
    """
    room_state = get_state()["room_state"].setdefault("Classroom 2015 Puzzle", "")
    if room_state == "True":
        print("✅ You've already solved this challenge.")
    elif answer == "42":
        print("✅ Correct! You move to the blackboard to write down the answer.")
        get_state()["room_state"]["Classroom 2015 Puzzle"] = "True"
        set_room_visited("Classroom 2015")
        print("Suddenly you see something on the desk.")
    else:
        print("❌ Incorrect. The chalk fades slightly.")
        print("You are disappointed and walk back to the corridor.")
        add_penalty(200, get_state())
        return "Corridor"
    return None


def enter_classroom2015():
    """Enter Classroom 2.015 and handle player interactions within this room."""

    print("\n🏫 You step into Classroom 2.015.")
    print(
        "The classroom is silent and eerily empty. Rows of desk cast long shadows in the moonlight."
    )
    print(
        "The door creaks shut behind you... it feels like you are the only one here tonight."
    )

    # --- Command loop ---
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue
        elif command.startswith("take "):
            item = command[5:].strip()
            handle_take(item)

        elif command.startswith("go "):
            destination = command[3:].strip()
            result = handle_go(destination)
            if result:
                return result

        elif command.startswith("answer "):
            answer = command[7:].strip()
            result = handle_answer(answer)
            if result:
                return result

        else:
            print("❓ Unknown command. Type '?' to see available commands.")
