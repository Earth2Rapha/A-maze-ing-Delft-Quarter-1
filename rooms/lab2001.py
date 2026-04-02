"""Lab 2001

A computer lab that requires a USB stick to interact with the systems. Player
must log in to a computer and insert the USB stick to uncover a riddle that
provides access to the Equinox Room.

Items available:
- USB stick contents reveal code 'eq666'

Player objectives:
- Log into the computer using code '2450'
- Insert USB stick to reveal the riddle
- Collect the code 'eq666'
- Exit to the corridor
"""

from utils.room_state_manager import (
    set_room_locked,
    set_room_completed,
    set_room_visited,
)
from utils.score_manager import add_penalty

from utils.utils import (
    get_state,
    have_item,
    add_item,
    clear_screen,
    handle_basic_commands,
    handle_basic_help,
)


def enter_lab_2001():
    """Enter the computer lab 2001."""

    state = get_state()
    # Checks if player already has USB stick required to access the lab
    if not have_item("USB Stick (Classroom 2015)"):
        print("\n🚪 You try to enter lab2001, but it seems you're missing something...")
        print("You'll need a USB stick for this room to make sense.")
        return "Corridor"

    # initial room description
    clear_screen()
    print("\n💻 You enter lab 2.001. The room is filled with humming computers.")
    print("Rows of machines flow faintly in the dark, waiting for someone to log in")

    room_state = state["room_state"]
    room_state.setdefault("Lab 2001 Logged In", "False")
    room_state.setdefault("Lab 2001 USB Used", "False")
    # logged_in = False
    # usb_used = False

    def handle_look():
        """Describe the lab and the state of the computers depending on player actions."""
        logged_in = room_state["Lab 2001 Logged In"] == "True"
        usb_used = room_state["Lab 2001 USB Used"] == "True"
        print("\nYou look around")
        if not logged_in:
            print("The computers ask for a login access code.")
        elif logged_in and not usb_used:
            print("The computer is logged in. Maybe you can insert the usb stick?")
        elif usb_used:
            print("The USB revealed the following message:")
            print('"In the equinox room, the posters hang in perfect balance...')
            print('but one hides more than art."')
        print("- Possible exits: corridor")

    def handle_login(code):
        """Attempt to log into the lab computer using an access code.

        Args:
            code (str): The code entered by the player.
        """
        if have_item("2450 (Classroom 2015)"):
            if code == "2450":
                if room_state["Lab 2001 Logged In"] == "True":
                    print("You’re already logged into the system.")
                else:
                    print("✅ Access granted. The computer desktop flickers to life.")
                    room_state["Lab 2001 Logged In"] = "True"
                    set_room_visited("Lab 2001")
            else:
                print("❌ Wrong access code. The computer beeps softly.")
                add_penalty(50, get_state())
        else:
            print("❌ You don’t have any access code to use.")

    def handle_use(item):
        """Handle using items in the lab, primarily the USB stick.

        Args:
            item (str): Item the player wants to use (e.g., "usb").
        """
        logged_in = room_state["Lab 2001 Logged In"] == "True"
        usb_used = room_state["Lab 2001 USB Used"] == "True"

        if item == "usb":
            if not logged_in:
                print("❌ You need to log in before using the USB stick.")
                return
            if usb_used:
                print(
                    "You already used the USB stick — the riddle is still on the screen."
                )
                return
            print("💾 You insert the USB stick into the computer...")
            print("The screen flickers, revealing a strange riddle:")
            print(
                '"In the Equinox Room, the posters hang in perfect balance... but one hides more than art."'
            )
            print("Beneath the riddle, a code flashes briefly: 'eq666'")
            room_state["Lab 2001 USB Used"] = "True"
        else:
            print(f"❌ You can't use '{item}' here.")

    def handle_take(item):
        """Allow player to take the revealed code manually."""
        usb_used = room_state["Lab 2001 USB Used"] == "True"
        if item == "code":
            if not usb_used:
                print(
                    "❌ There’s no code visible yet. Maybe try logging in/using the USB first."
                )
            elif have_item("eq666 (Lab 2001)"):
                print("You already noted down the code 'eq666'.")
            else:
                print("🧾 You carefully write down the code 'eq666' from the screen.")
                add_item("eq666 (Lab 2001)")
                set_room_completed("Lab 2001")
        else:
            print(f"❌ There’s nothing called '{item}' to take here.")

        if have_item("eq666 (Lab 2001)"):
            set_room_completed("Lab 2001")
            print("✅ You've collected everything from this room. It's now completed!")

            # Unlock lab 2001 once classroom2015 is completed
            set_room_locked("Equinox Room", locked=False)
            print("🔓 A new room has been unlocked... Equinox room is now open!")

    def handle_go(destination):
        """Handle movement out of the lab to another room.

        Args:
            destination (str): The room to go to.

        Returns:
            str | None: Returns "corridor" if leaving successfully, else None.
        """
        if destination in ["corridor", "back"]:
            # if room_state["Lab 2001 USB Used"] == "True":
            #     set_room_completed("Lab 2001")
            print("🚪 You leave the lab and step back into the corridor.")
            return "Corridor"
        else:
            print(f"❌ You can’t go to '{destination}' from here.")
            return None

    def handle_help():
        """Display available commands for the player in the lab."""
        handle_basic_help()
        logged_in = room_state["Lab 2001 Logged In"] == "True"
        usb_used = room_state["Lab 2001 USB Used"] == "True"

        print("- login <code>       : Try to log into the computer (needs code 2450).")
        if logged_in and not usb_used:
            print("- use usb            : Insert the USB stick to check its contents.")
        if usb_used and not have_item("eq666 (Lab 2001)"):
            print(
                "- take code          : Write down the code displayed on the screen ('eq666')."
            )

    while True:
        if (get_state().get('is_paused', False)):
            return get_state().get('current_room', 'Corridor')
        
        command = input("\n> ").strip().lower()

        if handle_basic_commands(command, handle_look, handle_help):
            continue
        elif command.startswith("login "):
            handle_login(command[6:].strip())
        elif command.startswith("use "):
            handle_use(command[4:].strip())
        elif command.startswith("take "):
            handle_take(command[5:].strip())
        elif command.startswith("go "):
            result = handle_go(command[3:].strip())
            if result:
                return result
        else:
            print("❓ Unknown command. Type '?' to see available commands.")
