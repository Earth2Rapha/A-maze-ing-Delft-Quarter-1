"""Module for managing room states in the game.

Provides functions to get and set the visited, locked, and completed
status of rooms.
"""

from utils.utils import get_state


def get_room_locked(room_name: str) -> bool:
    """Check if a room is locked.

    Args:
        room_name (str): The name of the room to check.

    Returns:
        bool: True if the room is locked, False otherwise.
    """
    return get_state()["rooms_data"].get(room_name, [False, False, False])[1]


def set_room_locked(room_name: str, locked: bool = False):
    """Set the locked status of a specified room.

    Args:
        room_name (str): The name of the room to set.
        locked (bool): The locked status to set. Default is False (unlocked).
    """
    get_state()["rooms_data"][room_name][1] = locked


def get_room_visited(room_name: str) -> bool:
    """Check if a room has been visited.

    Args:
        room_name (str): The name of the room to check.

    Returns:
        bool: True if the room has been visited, False otherwise.
    """
    return get_state()["rooms_data"].get(room_name, [False, False, False])[0]


def set_room_visited(room_name: str, visited: bool = True):
    """Mark a specified room as visited.

    Args:
        room_name (str): The name of the room to mark as visited.
    """
    get_state()["rooms_data"][room_name][0] = visited


def get_room_completed(room_name: str) -> bool:
    """Check if a room has been completed.

    Args:
        room_name (str): The name of the room to check.

    Returns:
        bool: True if the room has been completed, False otherwise.
    """
    return get_state()["rooms_data"].get(room_name, [False, False, False])[2]


def set_room_completed(room_name: str, completed: bool = True):
    """Mark a specified room as completed.

    Args:
        room_name (str): The name of the room to mark as completed.
    """
    get_state()["rooms_data"][room_name][2] = completed
