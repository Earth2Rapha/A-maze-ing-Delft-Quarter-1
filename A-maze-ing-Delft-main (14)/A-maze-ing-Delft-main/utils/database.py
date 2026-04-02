"""Database management module for the A-maze-ing Delft game.

This module provides a comprehensive interface for managing all database operations
including player profiles, inventory, room states, and game progress tracking.
It uses SQLite as the backend database and implements proper connection management
and error handling.

Typical usage example:
    >>> player_id = get_player_by_name("Alice")
    >>> profiles = get_all_player_profiles("Alice")
    >>> inventory = get_profile_inventory(profile_id)
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from time import time

# Default room status format: [visited, locked, completed]
DEFAULT_ROOM_STATUS: dict[str, list[bool]] = {
    "Corridor": [True, False, True],
    # Lizzy's Rooms
    "Classroom 2015": [False, False, False],
    "Lab 2001": [False, True, False],
    "Equinox Room": [False, True, False],
    "Front Desk Office": [False, True, False],
    # Tin's Room
    "Lab 2003": [False, False, False],
    # Adrian's Rooms
    "Classroom 2035": [False, False, False],
    "Project Room 3": [False, False, False],
    "Storage Room": [False, False, False],
    # Raphael's Rooms
    "Classroom 2031": [False, True, False],
    "Project Room 2": [False, True, False],
    "Teachers Room 1": [False, False, False],
    # Aissa's Rooms
    "Project Room 1": [False, False, False],
}

DB_PATH = Path(__file__).resolve().parent.parent / "mazeGameDatabase.db"


@contextmanager
def get_db_connection():
    """Context manager for database connections.

    Ensures proper connection handling with automatic commit on success
    and rollback on error. Also enables foreign key constraints.

    Yields:
        tuple: A tuple containing (connection, cursor) objects.

    Example:
        >>> with get_db_connection() as (conn, cur):
        ...     cur.execute("SELECT * FROM Players")
        ...     results = cur.fetchall()
    """
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()
    try:
        yield conn, cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()


def get_player_by_name(name: str) -> int | None:
    """Retrieve the player ID associated with a player name.

    Args:
        name: The player's name to look up.

    Returns:
        The player ID if found, None otherwise.

    Raises:
        sqlite3.Error: If a database error occurs.

    Example:
        >>> player_id = get_player_by_name("Alice")
        >>> if player_id:
        ...     print(f"Player ID: {player_id}")
    """
    with get_db_connection() as (_, cursor):
        row = cursor.execute(
            "SELECT player_id FROM Players WHERE name = ?", (name,)
        ).fetchone()
        return row[0] if row else None


def get_profile_by_names(player_name: str, profile_name: str) -> int | None:
    """Retrieve the profile ID for a given player and profile name.

    Args:
        player_name: The player's name.
        profile_name: The profile name within that player's account.

    Returns:
        The profile ID if found, None otherwise.

    Raises:
        sqlite3.Error: If a database error occurs.

    Example:
        >>> profile_id = get_profile_by_names("Alice", "Adventure1")
        >>> if profile_id:
        ...     print(f"Profile ID: {profile_id}")
    """
    player_id = get_player_by_name(player_name)
    if not player_id:
        return None

    with get_db_connection() as (_, cursor):
        row = cursor.execute(
            "SELECT profile_id FROM Profiles WHERE name = ? AND player_id = ?",
            (profile_name, player_id),
        ).fetchone()
        return row[0] if row else None


def create_player(name: str) -> int:
    """Create a new player in the database.

    Args:
        name: The player's name.

    Returns:
        The newly created player's ID.

    Raises:
        sqlite3.IntegrityError: If player name already exists.
        sqlite3.Error: If a database error occurs.

    Example:
        >>> player_id = create_player("Bob")
        >>> print(f"Created player with ID: {player_id}")
    """
    with get_db_connection() as (_, cursor):
        cursor.execute("INSERT INTO Players (name) VALUES (?)", (name,))
        player_id = cursor.lastrowid
        if player_id is None:
            raise sqlite3.Error("Failed to create player")
        return player_id


def get_all_players() -> list[str]:
    """Retrieve all player names from the database.

    Returns:
        A list of all player names, sorted alphabetically.

    Example:
        >>> players = get_all_players()
        >>> for player in players:
        ...     print(player)
    """
    with get_db_connection() as (_, cursor):
        return [
            row[0]
            for row in cursor.execute(
                "SELECT name FROM Players ORDER BY name"
            ).fetchall()
        ]


def create_profile(name: str, player_name: str) -> int:
    """Create a new profile for a player.

    Args:
        name: The profile name.
        player_name: The associated player's name.

    Returns:
        The newly created profile's ID.

    Raises:
        ValueError: If the player doesn't exist.
        sqlite3.Error: If a database error occurs.

    Example:
        >>> profile_id = create_profile("Adventure1", "Alice")
        >>> print(f"Created profile with ID: {profile_id}")
    """
    player_id = get_player_by_name(player_name)
    if not player_id:
        raise ValueError(f"Player '{player_name}' does not exist")

    with get_db_connection() as (_, cursor):
        cursor.execute(
            "INSERT INTO Profiles (name, player_id, play_time, score, current_room) "
            "VALUES (?, ?, 0, 0, 'Corridor')",
            (name, player_id),
        )
        profile_id = cursor.lastrowid
        if profile_id is None:
            raise sqlite3.Error("Failed to create profile")
        return profile_id


def get_all_player_profiles(player_name: str) -> list[str]:
    """Retrieve all profile names associated with a player.

    Args:
        player_name: The player's name.

    Returns:
        A list of profile names for the player, sorted alphabetically.
        Returns empty list if player doesn't exist.

    Example:
        >>> profiles = get_all_player_profiles("Alice")
        >>> for profile in profiles:
        ...     print(profile)
    """
    player_id = get_player_by_name(player_name)
    if not player_id:
        return []

    with get_db_connection() as (_, cursor):
        return [
            row[0]
            for row in cursor.execute(
                "SELECT name FROM Profiles WHERE player_id = ? ORDER BY name",
                (player_id,),
            ).fetchall()
        ]


def _get_or_create_item_id_with_cursor(cursor, item_name: str) -> int:
    """Internal: Retrieve or create item ID using provided cursor.

    Args:
        cursor: Database cursor to use for queries.
        item_name: The item's name/identifier.

    Returns:
        The item ID (existing or newly created).

    Raises:
        sqlite3.Error: If a database error occurs.
    """
    # Try to find existing item
    row = cursor.execute(
        "SELECT item_id FROM Items WHERE item_name = ?", (item_name,)
    ).fetchone()
    if row:
        return row[0]

    # Insert new item and return its id
    cursor.execute("INSERT INTO Items (item_name) VALUES (?)", (item_name,))
    item_id = cursor.lastrowid
    if item_id is None:
        raise sqlite3.Error("Failed to create item")
    return item_id


def update_profile_inventory(profile_id: int, inventory: list[str]) -> None:
    """Update the complete inventory for a profile.

    This function replaces the entire inventory with the provided items.
    Any items not in the new inventory list will be removed.

    Args:
        profile_id: The profile's unique identifier.
        inventory: List of item names to set as the profile's inventory.

    Raises:
        sqlite3.Error: If a database error occurs.

    Example:
        >>> update_profile_inventory(1, ["Key", "Map", "Compass"])
    """
    with get_db_connection() as (_, cursor):
        cursor.execute("DELETE FROM Inventory WHERE profile_id = ?", (profile_id,))
        if inventory:  # Only insert if there are items
            cursor.executemany(
                "INSERT INTO Inventory (profile_id, item_id) VALUES (?, ?)",
                [
                    (profile_id, _get_or_create_item_id_with_cursor(cursor, item_name))
                    for item_name in inventory
                ],
            )


def get_profile_inventory(profile_id: int) -> list[str]:
    """Retrieve all inventory items for a profile.

    Args:
        profile_id: The profile's unique identifier.

    Returns:
        A list of item names in the profile's inventory.
        Returns empty list if profile has no items.

    Example:
        >>> inventory = get_profile_inventory(1)
        >>> for item in inventory:
        ...     print(f"- {item}")
    """
    with get_db_connection() as (_, cursor):
        rows = cursor.execute(
            """
            SELECT Items.item_name
            FROM Inventory
            JOIN Items ON Inventory.item_id = Items.item_id
            WHERE Inventory.profile_id = ?
            """,
            (profile_id,),
        ).fetchall()
        return [row[0] for row in rows]


def get_profile_current_room(profile_id: int) -> str:
    """Retrieve the current room for a profile.

    Args:
        profile_id: The profile's unique identifier.

    Returns:
        The name of the current room. Defaults to "Corridor" if not found.

    Example:
        >>> current_room = get_profile_current_room(1)
        >>> print(f"Player is in: {current_room}")
    """
    with get_db_connection() as (_, cursor):
        row = cursor.execute(
            "SELECT current_room FROM Profiles WHERE profile_id = ?",
            (profile_id,),
        ).fetchone()
        return row[0] if row else "Corridor"


def update_profile_progress(state: dict) -> None:
    """Update profile's current room and play time in the database.

    This function updates the profile with the current game state,
    incrementing the play time by the elapsed session time.

    Args:
        state: Dictionary containing:
            - profile_id: The profile's unique identifier
            - current_room: The name of the current room
            - start_time: Timestamp when the session started

    Raises:
        KeyError: If required keys are missing from state dict.
        sqlite3.Error: If a database error occurs.

    Example:
        >>> state = {"profile_id": 1, "current_room": "Lab 2001", "start_time": time()}
        >>> update_profile_progress(state)
    """
    profile_id = state["profile_id"]
    current_room = state["current_room"]
    play_time = int(time() - state["start_time"])

    with get_db_connection() as (_, cursor):
        cursor.execute(
            "UPDATE Profiles SET current_room = ?, play_time = play_time + ? WHERE profile_id = ?",
            (current_room, play_time, profile_id),
        )


def update_profile_data(state: dict) -> None:
    """Update profile progress, inventory, room statuses, and room states in a single transaction.

    This function combines multiple update operations into a single database transaction
    to avoid locking issues and improve performance.

    Args:
        state: Dictionary containing:
            - profile_id: The profile's unique identifier
            - current_room: The name of the current room
            - start_time: Timestamp when the session started

    Raises:
        KeyError: If required keys are missing from state dict.
        sqlite3.Error: If a database error occurs.

    Example:
        >>> state = {"profile_id": 1, "current_room": "Lab 2001", "start_time": time()}
        >>> inventory = ["Key", "Map", "Compass"]
        >>> room_data = {"Corridor": [True, False, True], "Lab 2001": [True, False, False]}
        >>> room_state = {"puzzle_completed": 1, "door_unlocked": 1}
        >>> update_profile_data(state, inventory, room_data, room_state)
    """
    profile_id = state["profile_id"]
    current_room = state["current_room"]
    inventory = state.get("inventory")
    room_data = state.get("rooms_data")
    room_state = state.get("room_state")
    penalty = state.get("penalty", 0)
    play_time = int(time() - state["start_time"])

    with get_db_connection() as (_, cursor):
        # Update profile progress
        cursor.execute(
            "UPDATE Profiles SET current_room = ?, play_time = play_time + ?, "
            "penalty = ? WHERE profile_id = ?",
            (current_room, play_time, penalty, profile_id),
        )

        # Update inventory if provided
        if inventory is not None:
            cursor.execute("DELETE FROM Inventory WHERE profile_id = ?", (profile_id,))
            if inventory:  # Only insert if there are items
                cursor.executemany(
                    "INSERT INTO Inventory (profile_id, item_id) VALUES (?, ?)",
                    [
                        (
                            profile_id,
                            _get_or_create_item_id_with_cursor(cursor, item_name),
                        )
                        for item_name in inventory
                    ],
                )

        # Update room statuses if provided
        if room_data is not None:
            cursor.execute(
                "DELETE FROM RoomVisited WHERE profile_id = ?", (profile_id,)
            )
            if room_data:  # Only insert if there is data
                cursor.executemany(
                    "INSERT INTO RoomVisited "
                    "(profile_id, room_name, room_visited, room_locked, room_completed) "
                    "VALUES (?, ?, ?, ?, ?)",
                    [
                        (
                            profile_id,
                            room_name,
                            int(status[0]),
                            int(status[1]),
                            int(status[2]),
                        )
                        for room_name, status in room_data.items()
                    ],
                )

        # Update room states if provided
        if room_state is not None:
            cursor.execute("DELETE FROM RoomState WHERE profile_id = ?", (profile_id,))
            if room_state:
                cursor.executemany(
                    "INSERT INTO RoomState (profile_id, state_id, state_value) VALUES (?, ?, ?)",
                    [
                        (
                            profile_id,
                            _get_or_create_state_id_with_cursor(cursor, state_name),
                            state_value,
                        )
                        for state_name, state_value in room_state.items()
                    ],
                )


def get_all_room_statuses(profile_id: int) -> dict[str, list[bool]]:
    """Retrieve room statuses for a profile.

    Merges database entries with default room configurations to ensure
    all rooms are included, using defaults for any missing entries.

    Args:
        profile_id: The profile's unique identifier.

    Returns:
        Dictionary mapping room names to status lists [visited, locked, completed].

    Example:
        >>> room_data = get_all_room_statuses(1)
        >>> for room, status in room_data.items():
        ...     visited, locked, completed = status
        ...     print(f"{room}: visited={visited}, locked={locked}, completed={completed}")
    """
    # Make a shallow copy of the dict and copy each list value so callers
    # receive an independent structure. Using dict.copy() alone leaves the
    # inner lists shared which can cause cross-profile mutations and make
    # saved status appear incorrect.
    room_data = {room: status.copy() for room, status in DEFAULT_ROOM_STATUS.items()}

    with get_db_connection() as (_, cursor):
        rows = cursor.execute(
            "SELECT room_name, room_visited, room_locked, room_completed "
            "FROM RoomVisited WHERE profile_id = ?",
            (profile_id,),
        ).fetchall()

        for row in rows:
            room_data[row[0]] = [bool(row[1]), bool(row[2]), bool(row[3])]

    return room_data


def update_all_room_statuses(profile_id: int, room_data: dict[str, list[bool]]) -> None:
    """Update all room statuses for a profile.

    This function replaces all room status data for a profile with
    the provided data.

    Args:
        profile_id: The profile's unique identifier.
        room_data: Dictionary mapping room names to status lists [visited, locked, completed].

    Raises:
        sqlite3.Error: If a database error occurs.

    Example:
        >>> room_data = {
        ...     "Corridor": [True, False, True],
        ...     "Lab 2001": [True, False, False]
        ... }
        >>> update_all_room_statuses(1, room_data)
    """
    with get_db_connection() as (_, cursor):
        cursor.execute("DELETE FROM RoomVisited WHERE profile_id = ?", (profile_id,))
        if room_data:  # Only insert if there is data
            cursor.executemany(
                "INSERT INTO RoomVisited "
                "(profile_id, room_name, room_visited, room_locked, room_completed) "
                "VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        profile_id,
                        room_name,
                        int(status[0]),
                        int(status[1]),
                        int(status[2]),
                    )
                    for room_name, status in room_data.items()
                ],
            )


def _get_or_create_state_id_with_cursor(cursor, state_name: str) -> int:
    """Internal: Retrieve or create state ID using provided cursor.

    Args:
        cursor: Database cursor to use for queries.
        state_name: The state's name/identifier.

    Returns:
        The state ID (existing or newly created).

    Raises:
        sqlite3.Error: If a database error occurs.
    """
    # Try to find existing state
    row = cursor.execute(
        "SELECT state_id FROM State WHERE state_name = ?", (state_name,)
    ).fetchone()
    if row:
        return row[0]

    # Insert new state and return its id
    cursor.execute("INSERT INTO State (state_name) VALUES (?)", (state_name,))
    state_id = cursor.lastrowid
    if state_id is None:
        raise sqlite3.Error("Failed to create state")
    return state_id


def get_profile_room_states(profile_id: int) -> dict[str, int]:
    """Retrieve all custom room states for a profile.

    Room states are custom key-value pairs that can store arbitrary
    game state information (e.g., puzzle progress, NPC interactions).

    Args:
        profile_id: The profile's unique identifier.

    Returns:
        Dictionary mapping state names to their integer values.
        Returns empty dict if no states exist.

    Example:
        >>> room_states = get_profile_room_states(1)
        >>> if "door_unlocked" in room_states:
        ...     print(f"Door status: {room_states['door_unlocked']}")
    """
    with get_db_connection() as (_, cursor):
        rows = cursor.execute(
            """
            SELECT State.state_name, RoomState.state_value
            FROM RoomState
            JOIN State ON RoomState.state_id = State.state_id
            WHERE RoomState.profile_id = ?
            """,
            (profile_id,),
        ).fetchall()
        return {row[0]: row[1] for row in rows}


def update_profile_room_states(profile_id: int, room_state: dict[str, int]) -> None:
    """Update all custom room states for a profile.

    This function replaces all room state data for a profile with
    the provided data. Room states are custom key-value pairs for
    storing game-specific state information.

    Args:
        profile_id: The profile's unique identifier.
        room_state: Dictionary mapping state names to integer values.

    Raises:
        sqlite3.Error: If a database error occurs.

    Example:
        >>> states = {"puzzle_completed": 1, "door_unlocked": 1, "npc_talked": 1}
        >>> update_profile_room_states(1, states)
    """
    with get_db_connection() as (_, cursor):
        cursor.execute("DELETE FROM RoomState WHERE profile_id = ?", (profile_id,))
        if room_state:  # Only insert if there are states
            cursor.executemany(
                "INSERT INTO RoomState (profile_id, state_id, state_value) VALUES (?, ?, ?)",
                [
                    (
                        profile_id,
                        _get_or_create_state_id_with_cursor(cursor, state_name),
                        state_value,
                    )
                    for state_name, state_value in room_state.items()
                ],
            )


def get_profile_details_by_names(player_name: str, profile_name: str) -> tuple | None:
    """Retrieve detailed profile information using player and profile names.

    Args:
        player_name: The player's name.
        profile_name: The profile name within that player's account.

    Returns:
        Tuple containing (profile_name, play_time, score, profile_id) if found,
        None otherwise.

    Example:
        >>> details = get_profile_details_by_names("Alice", "Adventure1")
        >>> if details:
        ...     name, play_time, score, profile_id = details
        ...     print(f"{name}: Score {score}, Time {play_time}s")
    """
    player_id = get_player_by_name(player_name)
    if not player_id:
        return None

    with get_db_connection() as (_, cursor):
        row = cursor.execute(
            """
            SELECT name, play_time, score, profile_id
            FROM Profiles
            WHERE player_id = ? AND name = ?
            """,
            (player_id, profile_name),
        ).fetchone()

        return row


def get_profile_details_by_id(profile_id: int) -> tuple | None:
    """Retrieve comprehensive profile information using profile ID.

    This function performs a join with the Players table to include
    the associated player name.

    Args:
        profile_id: The profile's unique identifier.

    Returns:
        Tuple containing (profile_name, play_time, player_id, score, player_name)
        if found, None otherwise.

    Example:
        >>> details = get_profile_details_by_id(1)
        >>> if details:
        ...     prof_name, play_time, player_id, score, player_name = details
        ...     print(f"Profile '{prof_name}' owned by {player_name}")
        ...     print(f"Score: {score}, Play time: {play_time}s")
    """
    with get_db_connection() as (_, cursor):
        row = cursor.execute(
            """
            SELECT 
                Profiles.name AS profile_name,
                Profiles.play_time,
                Profiles.player_id,
                Profiles.score,
                Profiles.penalty,
                Players.name AS player_name
            FROM Profiles
            JOIN Players
                ON Profiles.player_id = Players.player_id
            WHERE Profiles.profile_id = ?
            """,
            (profile_id,),
        ).fetchone()

        return row


def save_player_score(score: float, profile_id: int):
    """Save the player's score to the database.

    Args:
        score: The score to save.
        profile_id: The profile ID to update.
    """
    with get_db_connection() as (_, cursor):
        cursor.execute(
            "UPDATE Profiles SET score = ? WHERE profile_id = ?",
            (
                score,
                profile_id,
            ),
        )


def get_penalty_from_database(profile_id: int) -> int:
    """Get the current penalty points for a profile.

    Args:
        profile_id: The profile ID to query.

    Returns:
        The total penalty points for this profile.

    Example:
        >>> penalty = get_penalty_from_database(1)
        >>> print(f"Current penalty: {penalty} points")
    """
    with get_db_connection() as (_, cursor):
        row = cursor.execute(
            "SELECT penalty FROM Profiles WHERE profile_id = ?",
            (profile_id,),
        ).fetchone()
        return row[0] if row and row[0] is not None else 0


def clear_all_data() -> None:
    """Delete all data from the database while preserving the schema.

    This removes all rows from the application's tables (Players, Profiles,
    Inventory, Items, RoomVisited, State, RoomState) and resets the sqlite
    autoincrement sequences so IDs will start again at 1 on next inserts.

    Use with care: this is destructive and irreversible.
    """

    tables_to_clear = [
        "Inventory",
        "RoomVisited",
        "RoomState",
        "Items",
        "State",
        "Profiles",
        "Players",
    ]

    with get_db_connection() as (_, cursor):
        # Delete rows from all data tables
        for table in tables_to_clear:
            cursor.execute(f"DELETE FROM {table}")

        # Reset sqlite_sequence so AUTOINCREMENT counters restart (if present)
        # Note: sqlite_sequence exists only if AUTOINCREMENT was used.
        # sqlite_sequence exists only if AUTOINCREMENT was used. Catch
        # sqlite3.OperationalError if the table doesn't exist instead of
        # catching all exceptions.
        try:
            cursor.execute("DELETE FROM sqlite_sequence")
        except sqlite3.OperationalError:
            # If sqlite_sequence doesn't exist, ignore the error
            pass
