"""Storage Room

In this room, the player encounters the janitor.
You can talk to him and help him find his missing items (broom, caution sign, lorax minifigure).
Once all items are returned, the janitor rewards you with a flashlight.

Items Involved:
    - "Broom (Classroom 2035)"
    - "Caution Sign (Project Room 3)"
    - "Lorax Minifigure (Classroom 2035)"
Reward:
    - "flashlight"
"""

from utils.room_state_manager import (
    set_room_visited,
    set_room_completed,
    get_room_visited,
    get_room_completed,
)

from utils.utils import (
    handle_basic_help,
    handle_basic_commands,
    add_item,
    have_item,
    remove_item,
    get_state,
)



def enter_storage_room():
    """Handle player interactions inside the Storage Room.

    This function manages all possible actions, dialogue, and interactions
    that occur when the player enters the storage room.

    Returns:
        str: The name of the next room to transition to (e.g., "corridor").
    """

    print("You enter the storage room. It's quite dark besides a single bulb.")
    print(
        "You see a janitor in the corner of the room. He seems to notice you, but says nothing."
    )

    def handle_help():
        """Display available commands in the storage room."""
        handle_basic_help()
        print("- go janitor          : Aproach the janitor.")
        if get_room_visited("Storage Room"):
            print("- give [object]       : Give the janitor one of your items.")

    def handle_look():
        """Describe the surroundings of the storage room."""
        print("You take a look around. Nothing seems to catch your eye really.")
        print("You see the janitor standing in the corner. Menacingly.")

    def handle_janitor():
        """Handle dialogue with the janitor."""
        if not get_room_visited("Storage Room"):
            set_room_visited("Storage Room")
            print("You approach the janitor.")
            print('The janitor says "Hey kid, help me out here."')
            print('"I forgot where I left some of my items."')
            print('"Bring them to me and I will make it worth your while!"')
        elif get_room_completed("Storage Room"):
            print('The janitor says "Thanks again, kid!"')
        else:
            print("You go back to the janitor")
            print('He asks you "Do you come bearing my tools?"')

    def handle_give(item: str):
        """Handle giving items to the janitor.

        Args:
            item (str): The item the player tries to give to the janitor.
        """
        if (
            have_item("Caution Sign (Project Room 3) (Given)")
            and have_item("Lorax Minifigure (Classroom 2035) (Given)")
            and have_item("Broom (Classroom 2035) (Given)")
        ):
            print("You already gave me all the missing items.")
            print("Thank you for that!")
        else:
            if (
                item == "broom"
                and have_item("Broom (Classroom 2035)")
                and not have_item("Broom (Classroom 2035) (Given)")
            ):
                print(
                    'The janitor, with a smile on his face, says "Oh, you found my broom!"'
                )
                add_item("Broom (Classroom 2035) (Given)")
                remove_item("Broom (Classroom 2035)")
            elif (
                item == "caution sign"
                and have_item("Caution Sign (Project Room 3)")
                and not have_item("Caution Sign (Project Room 3) (Given)")
            ):
                print("The janitor gratefully takes the caution sign you found.")
                add_item("Caution Sign (Project Room 3) (Given)")
                remove_item("Caution Sign (Project Room 3)")
            elif (
                item == "lorax minifigure"
                and have_item("Lorax Minifigure (Classroom 2035)")
                and not have_item("Lorax Minifigure (Classroom 2035) (Given)")
            ):
                print("The janitor seems happy that you found the lorax minifigure.")
                add_item("Lorax Minifigure (Classroom 2035) (Given)")
                remove_item("Lorax Minifigure (Classroom 2035)")
            elif (
                item != "broom" and item != "caution sign" and item != "lorax minifigure"
            ):
                print(
                    'The janitor says: "What even is this?? Why would you think it belongs to me?"'
                )
            else:
                print(
                    "The janitor says: \"What? You didn't even give me anything! "
                    'Or you already gave it to me..."'
                )

            if (
                have_item("Caution Sign (Project Room 3) (Given)")
                and have_item("Lorax Minifigure (Classroom 2035) (Given)")
                and have_item("Broom (Classroom 2035) (Given)")
            ):
                set_room_completed("Storage Room")
                add_item("_ _ _ _ 6 (Storage Room)")
                print("And that was the last of them. Good job, kid!")
                print("Here, for your help, I can offer you this weird code I found")
                print("Code: _ _ _ _ 6")
                print("I know it's not much, but I'm sure you'll find a use for it.")

    def handle_go(destination: str):
        """Handle player movement commands from inside the storage room.

        Args:
            destination (str): The destination entered after the 'go' command.

        Returns:
            str | None: The next room name if transitioning, otherwise None.
        """
        if destination == "corridor" or destination == "back":
            print("🚪 You open the door and step back into the corridor.")
            return "Corridor"
        elif destination == "janitor":
            handle_janitor()
        else:
            print(f"❌ You can't go to '{destination}' from here.")
            return None
        
    # ====== MAIN INTERACTION LOOP ======
    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue

        elif command.startswith("go "):
            destination = command[3:].strip()
            result = handle_go(destination)
            if result:
                return result

        elif command.startswith("give ") and get_room_visited("Storage Room"):
            item = command[5:].strip()
            handle_give(item)

        else:
            print("❓ Unknown command. Type '?' to see available commands.")
