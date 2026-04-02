"""Main Module for School Maze Game

This module initializes and runs the A-Maze-ing Delft game. It handles:

- Game introductions and story setup
- Player profile creation and management
- Loading and saving game state
- Room navigation and the main game loop

The game is structured around rooms, each with its own challenges, puzzles,
and rewards. This module coordinates the flow between rooms and maintains
persistent player state throughout the session.
"""

import sys
from collections.abc import Callable
from time import sleep, time

from rooms import (
    # Core
    enter_corridor,
    # Lizzy's Rooms
    enter_classroom2015,
    enter_equinox_room,
    enter_front_desk_office,
    enter_lab_2001,
    # Tin's Rooms
    enter_lab2003,
    # Adrian's Rooms
    enter_classroom2035,
    enter_project_room_3,
    enter_storage_room,
    # Raphael's Rooms
    enter_classroom2031,
    enter_project_room2,
    enter_teachers_room1,
    # Aissa's Rooms
    enter_project_room1,
)
from utils.database import (
    get_all_room_statuses,
    get_profile_by_names,
    get_profile_current_room,
    get_profile_inventory,
    get_profile_room_states,
    get_penalty_from_database,
)
from utils.profile_manager import handle_player_name, handle_profile
from utils.room_state_manager import set_room_locked, get_room_completed
from utils.utils import get_state

# Constants
INTRO_MESSAGE = r"""
 
 __  __                                     
|  \/  |               _____                        
| \  / | __ _ _______ / ____|                       
| |\/| |/ _` |_  / _ \| |  __  __ _ _ __ ___   ___  
| |  | | (_| |/ /| __/| | |_ |/ _` | '_ ` _ \ / _ \ 
|_|  |_|\__,_/___\___|| |__| | (_| | | | | | |  __/ 
		               \_____|\__,_|_| |_| |_|\___| 

      The A-Maze-ing Delft experience Awaits 
"""

STORY_MESSAGE = """
You wake up in a quiet, empty school.
The halls echo with the sound of your footsteps.
Somewhere inside... lies the exit.

Can you find it?

"""

LOADING_DELAY = 0.15
INTRO_LINE_DELAY = 0.05
FINAL_ROOM = "Front Desk Office"
INITIAL_ROOM = "Corridor"


# Room dispatcher mapping
ROOM_DISPATCHER: dict[str, Callable[[], str | None]] = {
    "Corridor": enter_corridor,
    "Lab 2003": enter_lab2003,
    "Classroom 2015": enter_classroom2015,
    "Lab 2001": enter_lab_2001,
    "Equinox Room": enter_equinox_room,
    "Front Desk Office": enter_front_desk_office,
    "Classroom 2035": enter_classroom2035,
    "Project Room 3": enter_project_room_3,
    "Storage Room": enter_storage_room,
    "Classroom 2031": enter_classroom2031,
    "Project Room 2": enter_project_room2,
    "Teachers Room 1": enter_teachers_room1,
    "Project Room 1": enter_project_room1,
}

REQUIRED_ROOMS = [
    "Classroom 2015",
    "Lab 2001",
    "Equinox Room",
    "Lab 2003",
    "Storage Room",
    "Classroom 2035",
    "Project Room 3",
    "Classroom 2031",
    "Project Room 2",
    "Teachers Room 1",
    "Project Room 1",
]


def all_required_rooms_completed() -> bool:
    """Check if all required rooms have been completed.

    iterates through the list of REQUIRED_ROOMS and verify that each one
    has been marked as completed in the game state.
    Returns:
        bool: True if all rooms are completed, False otherwise.
    """
    return all(get_room_completed(room) for room in REQUIRED_ROOMS)


def game_intro():
    """Execute the full game introduction sequence."""
    for line in INTRO_MESSAGE.splitlines():
        print(line)
        sleep(INTRO_LINE_DELAY)

    print("\nPress ENTER to begin your journey...")
    input()

    print("Initializing maze system...")
    for _ in range(3):
        for symbol in "|/-\\":
            sys.stdout.write(f"\rLoading {symbol}")
            sys.stdout.flush()
            sleep(LOADING_DELAY)
    print("\rAll systems ready!           ")
    sleep(0.5)
    print("Entering the Maze...\n")
    sleep(1)

    print(STORY_MESSAGE)
    input("Press ENTER to continue...")


def load_player_profile() -> tuple[str, str, int] | None:
    """Handle player name and profile selection.

    Returns:
        Tuple of (player_name, player_profile, profile_id) if successful, None otherwise.
    """
    player_name = handle_player_name()
    if not player_name:
        return None

    print(f"Welcome, {player_name}!")

    player_profile = handle_profile(player_name)
    if not player_profile:
        return None

    profile_id = get_profile_by_names(player_name, player_profile)
    if profile_id is None:
        print("Error: Could not load profile. Please try again.")
        return None

    return player_name, player_profile, profile_id


def initialize_game_state(profile_id: int, state: dict):
    """Initialize the game state for a given profile.

    Args:
        profile_id: The ID of the player's profile.
        state: The game state dictionary to populate.
    """
    state["profile_id"] = profile_id
    state["current_room"] = get_profile_current_room(profile_id)
    state["rooms_data"] = get_all_room_statuses(profile_id)
    state["room_state"] = get_profile_room_states(profile_id)

    # Load inventory
    state["inventory"].clear()
    state["inventory"] = get_profile_inventory(profile_id).copy()

    # Load penalty from database
    state["penalty"] = get_penalty_from_database(profile_id)

    # Initialize timing and flags
    state["start_time"] = time()
    state.setdefault(f"{FINAL_ROOM} Unlocked", False)


def check_and_unlock_final_room(state: dict):
    """Check if all required rooms are completed and unlock the final room.

    Args:
        state: The game state dictionary.
    """
    if all_required_rooms_completed() and not state.get(f"{FINAL_ROOM} Unlocked"):
        set_room_locked(FINAL_ROOM, False)
        print(f"\n🎉 You unlocked the last room, {FINAL_ROOM}!")
        state[f"{FINAL_ROOM} Unlocked"] = True


def dispatch_room(current_room: str, state: dict):
    """Dispatch to the appropriate room handler function.

    Args:
        current_room: The name of the current room.
        state: The game state dictionary.
    """
    room_handler = ROOM_DISPATCHER.get(current_room)

    if room_handler:
        state["current_room"] = room_handler()
    else:
        print(f"Unknown room: '{current_room}'. Returning to corridor.")
        state["current_room"] = enter_corridor()


def run_game_loop(state: dict):
    """Run the main game loop.

    Args:
        state: The game state dictionary.
    """
    while True:
        check_and_unlock_final_room(state)
        dispatch_room(state["current_room"], state)
        if state.get("is_paused", False):
            break


def main():
    """Main function to start the game."""
    game_intro()

    state = get_state()

    while True:
        profile_info = load_player_profile()
        if not profile_info:
            continue

        _, _, profile_id = profile_info
        initialize_game_state(profile_id, state)

        state["is_paused"] = False

        # Run the main game loop
        run_game_loop(state)


if __name__ == "__main__":
    main()
