"""Unit tests for the database module.

This test suite provides comprehensive coverage of all database operations
including player management, profile management, inventory tracking, and
room state management.
"""

import sys
import sqlite3
import tempfile
import unittest
from pathlib import Path
from time import time

from utils import database

sys.path.insert(0, str(Path(__file__).parent.parent))


def initialize_test_database():
    """Create the database schema for testing."""
    with database.get_db_connection() as (_, cursor):
        # Create Players table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Players (
                player_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """
        )

        # Create Profiles table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Profiles (
                profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                player_id INTEGER NOT NULL,
                play_time INTEGER DEFAULT 0,
                score REAL DEFAULT 0,
                penalty INTEGER DEFAULT 0,
                current_room TEXT DEFAULT 'Corridor',
                FOREIGN KEY (player_id) REFERENCES Players(player_id) ON DELETE CASCADE,
                UNIQUE(player_id, name)
            )
        """
        )

        # Create Items table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT UNIQUE NOT NULL
            )
        """
        )

        # Create Inventory table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Inventory (
                profile_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                FOREIGN KEY (profile_id) REFERENCES Profiles(profile_id) ON DELETE CASCADE,
                FOREIGN KEY (item_id) REFERENCES Items(item_id) ON DELETE CASCADE,
                PRIMARY KEY (profile_id, item_id)
            )
        """
        )

        # Create RoomVisited table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS RoomVisited (
                profile_id INTEGER NOT NULL,
                room_name TEXT NOT NULL,
                room_visited INTEGER DEFAULT 0,
                room_locked INTEGER DEFAULT 0,
                room_completed INTEGER DEFAULT 0,
                FOREIGN KEY (profile_id) REFERENCES Profiles(profile_id) ON DELETE CASCADE,
                PRIMARY KEY (profile_id, room_name)
            )
        """
        )

        # Create State table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS State (
                state_id INTEGER PRIMARY KEY AUTOINCREMENT,
                state_name TEXT UNIQUE NOT NULL
            )
        """
        )

        # Create RoomState table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS RoomState (
                profile_id INTEGER NOT NULL,
                state_id INTEGER NOT NULL,
                state_value INTEGER NOT NULL,
                FOREIGN KEY (profile_id) REFERENCES Profiles(profile_id) ON DELETE CASCADE,
                FOREIGN KEY (state_id) REFERENCES State(state_id) ON DELETE CASCADE,
                PRIMARY KEY (profile_id, state_id)
            )
        """
        )


class TestDatabaseConnection(unittest.TestCase):
    """Test database connection management."""

    def setUp(self):
        """Set up test database before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_get_db_connection_yields_connection_and_cursor(self):
        """Test that get_db_connection returns valid connection and cursor."""
        with database.get_db_connection() as (conn, cursor):
            self.assertIsInstance(conn, sqlite3.Connection)
            self.assertIsInstance(cursor, sqlite3.Cursor)

    def test_get_db_connection_enables_foreign_keys(self):
        """Test that foreign key constraints are enabled."""
        with database.get_db_connection() as (conn, cursor):
            result = cursor.execute("PRAGMA foreign_keys").fetchone()
            self.assertEqual(result[0], 1)

    def test_get_db_connection_commits_on_success(self):
        """Test that changes are committed on successful execution."""
        with database.get_db_connection() as (_, cursor):
            cursor.execute("INSERT INTO Players (name) VALUES ('TestPlayer')")

        with database.get_db_connection() as (_, cursor):
            result = cursor.execute(
                "SELECT name FROM Players WHERE name = 'TestPlayer'"
            ).fetchone()
            self.assertIsNotNone(result)
            self.assertEqual(result[0], "TestPlayer")

    def test_get_db_connection_rolls_back_on_error(self):
        """Test that changes are rolled back on error."""
        try:
            with database.get_db_connection() as (_, cursor):
                cursor.execute("INSERT INTO Players (name) VALUES ('TestPlayer2')")
                raise RuntimeError("Simulated error")
        except RuntimeError:
            pass

        with database.get_db_connection() as (_, cursor):
            result = cursor.execute(
                "SELECT name FROM Players WHERE name = 'TestPlayer2'"
            ).fetchone()
            self.assertIsNone(result)


class TestPlayerOperations(unittest.TestCase):
    """Test player-related database operations."""

    def setUp(self):
        """Set up test database before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_create_player_returns_player_id(self):
        """Test that create_player returns a valid player ID."""
        player_id = database.create_player("Alice")
        self.assertIsInstance(player_id, int)
        self.assertGreater(player_id, 0)

    def test_create_player_stores_name_correctly(self):
        """Test that player name is stored correctly."""
        player_id = database.create_player("Bob")
        retrieved_id = database.get_player_by_name("Bob")
        self.assertEqual(player_id, retrieved_id)

    def test_create_player_duplicate_name_raises_error(self):
        """Test that creating duplicate player raises IntegrityError."""
        database.create_player("Charlie")
        with self.assertRaises(sqlite3.IntegrityError):
            database.create_player("Charlie")

    def test_get_player_by_name_returns_none_for_nonexistent(self):
        """Test that get_player_by_name returns None for non-existent player."""
        result = database.get_player_by_name("NonExistentPlayer")
        self.assertIsNone(result)

    def test_get_all_players_returns_empty_list_initially(self):
        """Test that get_all_players returns empty list when no players exist."""
        players = database.get_all_players()
        self.assertEqual(players, [])

    def test_get_all_players_returns_all_players_sorted(self):
        """Test that get_all_players returns all players in sorted order."""
        database.create_player("Zara")
        database.create_player("Alice")
        database.create_player("Mike")

        players = database.get_all_players()
        self.assertEqual(players, ["Alice", "Mike", "Zara"])


class TestProfileOperations(unittest.TestCase):
    """Test profile-related database operations."""

    def setUp(self):
        """Set up test database with a player before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()
        self.player_id = database.create_player("TestPlayer")

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_create_profile_returns_profile_id(self):
        """Test that create_profile returns a valid profile ID."""
        profile_id = database.create_profile("Adventure1", "TestPlayer")
        self.assertIsInstance(profile_id, int)
        self.assertGreater(profile_id, 0)

    def test_create_profile_raises_error_for_nonexistent_player(self):
        """Test that create_profile raises ValueError for non-existent player."""
        with self.assertRaises(ValueError) as context:
            database.create_profile("Profile1", "NonExistentPlayer")
        self.assertIn("does not exist", str(context.exception))

    def test_get_all_player_profiles_returns_empty_list_initially(self):
        """Test that get_all_player_profiles returns empty list initially."""
        profiles = database.get_all_player_profiles("TestPlayer")
        self.assertEqual(profiles, [])

    def test_get_all_player_profiles_returns_all_profiles_sorted(self):
        """Test that get_all_player_profiles returns all profiles sorted."""
        database.create_profile("Zebra", "TestPlayer")
        database.create_profile("Apple", "TestPlayer")
        database.create_profile("Mango", "TestPlayer")

        profiles = database.get_all_player_profiles("TestPlayer")
        self.assertEqual(profiles, ["Apple", "Mango", "Zebra"])

    def test_get_all_player_profiles_returns_empty_for_nonexistent_player(self):
        """Test that get_all_player_profiles returns empty list for non-existent player."""
        profiles = database.get_all_player_profiles("NonExistent")
        self.assertEqual(profiles, [])

    def test_get_profile_by_names_returns_profile_id(self):
        """Test that get_profile_by_names returns correct profile ID."""
        profile_id = database.create_profile("Quest1", "TestPlayer")
        retrieved_id = database.get_profile_by_names("TestPlayer", "Quest1")
        self.assertEqual(profile_id, retrieved_id)

    def test_get_profile_by_names_returns_none_for_nonexistent(self):
        """Test that get_profile_by_names returns None for non-existent profile."""
        result = database.get_profile_by_names("TestPlayer", "NonExistent")
        self.assertIsNone(result)

    def test_get_profile_current_room_returns_corridor_by_default(self):
        """Test that new profiles start in Corridor."""
        profile_id = database.create_profile("NewProfile", "TestPlayer")
        current_room = database.get_profile_current_room(profile_id)
        self.assertEqual(current_room, "Corridor")

    def test_get_profile_current_room_returns_corridor_for_nonexistent(self):
        """Test that get_profile_current_room returns Corridor for non-existent profile."""
        current_room = database.get_profile_current_room(99999)
        self.assertEqual(current_room, "Corridor")

    def test_get_profile_details_by_names_returns_correct_info(self):
        """Test that get_profile_details_by_names returns correct information."""
        profile_id = database.create_profile("Details1", "TestPlayer")
        details = database.get_profile_details_by_names("TestPlayer", "Details1")

        self.assertIsNotNone(details)
        assert details is not None  # Type narrowing for linter
        self.assertEqual(details[0], "Details1")  # profile_name
        self.assertEqual(details[1], 0)  # play_time
        self.assertEqual(details[2], 0)  # score
        self.assertEqual(details[3], profile_id)  # profile_id

    def test_get_profile_details_by_names_returns_none_for_nonexistent(self):
        """Test that get_profile_details_by_names returns None for non-existent profile."""
        details = database.get_profile_details_by_names("TestPlayer", "NonExistent")
        self.assertIsNone(details)

    def test_get_profile_details_by_id_returns_correct_info(self):
        """Test that get_profile_details_by_id returns correct information."""
        profile_id = database.create_profile("Details2", "TestPlayer")
        details = database.get_profile_details_by_id(profile_id)

        self.assertIsNotNone(details)
        assert details is not None  # Type narrowing for linter
        self.assertEqual(details[0], "Details2")  # profile_name
        self.assertEqual(details[1], 0)  # play_time
        self.assertEqual(details[2], self.player_id)  # player_id
        self.assertEqual(details[3], 0)  # score
        self.assertEqual(details[4], "TestPlayer")  # player_name

    def test_get_profile_details_by_id_returns_none_for_nonexistent(self):
        """Test that get_profile_details_by_id returns None for non-existent profile."""
        details = database.get_profile_details_by_id(99999)
        self.assertIsNone(details)


class TestInventoryOperations(unittest.TestCase):
    """Test inventory-related database operations."""

    def setUp(self):
        """Set up test database with player and profile before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()
        self.player_id = database.create_player("TestPlayer")
        self.profile_id = database.create_profile("TestProfile", "TestPlayer")

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_get_profile_inventory_returns_empty_list_initially(self):
        """Test that new profiles have empty inventory."""
        inventory = database.get_profile_inventory(self.profile_id)
        self.assertEqual(inventory, [])

    def test_update_profile_inventory_adds_items(self):
        """Test that update_profile_inventory adds items correctly."""
        items = ["Key", "Map", "Compass"]
        database.update_profile_inventory(self.profile_id, items)

        inventory = database.get_profile_inventory(self.profile_id)
        self.assertEqual(sorted(inventory), sorted(items))

    def test_update_profile_inventory_replaces_existing_items(self):
        """Test that update_profile_inventory replaces existing inventory."""
        database.update_profile_inventory(self.profile_id, ["Key", "Map"])
        database.update_profile_inventory(self.profile_id, ["Compass", "Torch"])

        inventory = database.get_profile_inventory(self.profile_id)
        self.assertEqual(sorted(inventory), ["Compass", "Torch"])

    def test_update_profile_inventory_clears_inventory_with_empty_list(self):
        """Test that update_profile_inventory can clear inventory."""
        database.update_profile_inventory(self.profile_id, ["Key", "Map"])
        database.update_profile_inventory(self.profile_id, [])

        inventory = database.get_profile_inventory(self.profile_id)
        self.assertEqual(inventory, [])


class TestRoomStatusOperations(unittest.TestCase):
    """Test room status-related database operations."""

    def setUp(self):
        """Set up test database with player and profile before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()
        self.player_id = database.create_player("TestPlayer")
        self.profile_id = database.create_profile("TestProfile", "TestPlayer")

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_get_all_room_statuses_returns_defaults(self):
        """Test that get_all_room_statuses returns default statuses."""
        room_data = database.get_all_room_statuses(self.profile_id)

        self.assertIn("Corridor", room_data)
        self.assertEqual(room_data["Corridor"], [True, False, True])
        self.assertIn("Lab 2001", room_data)
        self.assertEqual(room_data["Lab 2001"], [False, True, False])

    def test_update_all_room_statuses_updates_data(self):
        """Test that update_all_room_statuses updates room data correctly."""
        new_data = {
            "Corridor": [True, False, True],
            "Lab 2001": [True, False, False],
            "Classroom 2015": [True, True, False],
        }
        database.update_all_room_statuses(self.profile_id, new_data)

        retrieved_data = database.get_all_room_statuses(self.profile_id)
        self.assertEqual(retrieved_data["Lab 2001"], [True, False, False])
        self.assertEqual(retrieved_data["Classroom 2015"], [True, True, False])

    def test_update_all_room_statuses_preserves_unspecified_defaults(self):
        """Test that update_all_room_statuses preserves defaults for unspecified rooms."""
        new_data = {"Lab 2001": [True, False, True]}
        database.update_all_room_statuses(self.profile_id, new_data)

        retrieved_data = database.get_all_room_statuses(self.profile_id)
        # Corridor should still have default values
        self.assertEqual(retrieved_data["Corridor"], [True, False, True])


class TestRoomStateOperations(unittest.TestCase):
    """Test room state-related database operations."""

    def setUp(self):
        """Set up test database with player and profile before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()
        self.player_id = database.create_player("TestPlayer")
        self.profile_id = database.create_profile("TestProfile", "TestPlayer")

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_get_profile_room_states_returns_empty_dict_initially(self):
        """Test that new profiles have no room states."""
        room_states = database.get_profile_room_states(self.profile_id)
        self.assertEqual(room_states, {})

    def test_update_profile_room_states_adds_states(self):
        """Test that update_profile_room_states adds states correctly."""
        states = {"puzzle_completed": 1, "door_unlocked": 1, "npc_talked": 1}
        database.update_profile_room_states(self.profile_id, states)

        retrieved_states = database.get_profile_room_states(self.profile_id)
        self.assertEqual(retrieved_states, states)

    def test_update_profile_room_states_replaces_existing_states(self):
        """Test that update_profile_room_states replaces existing states."""
        database.update_profile_room_states(self.profile_id, {"state1": 1, "state2": 2})
        database.update_profile_room_states(self.profile_id, {"state3": 3, "state4": 4})

        retrieved_states = database.get_profile_room_states(self.profile_id)
        self.assertEqual(retrieved_states, {"state3": 3, "state4": 4})

    def test_update_profile_room_states_clears_states_with_empty_dict(self):
        """Test that update_profile_room_states can clear states."""
        database.update_profile_room_states(self.profile_id, {"state1": 1})
        database.update_profile_room_states(self.profile_id, {})

        retrieved_states = database.get_profile_room_states(self.profile_id)
        self.assertEqual(retrieved_states, {})


class TestProfileProgressOperations(unittest.TestCase):
    """Test profile progress tracking operations."""

    def setUp(self):
        """Set up test database with player and profile before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()
        self.player_id = database.create_player("TestPlayer")
        self.profile_id = database.create_profile("TestProfile", "TestPlayer")

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_update_profile_progress_updates_current_room(self):
        """Test that update_profile_progress updates current room."""
        state = {
            "profile_id": self.profile_id,
            "current_room": "Lab 2001",
            "start_time": time() - 10,  # 10 seconds ago
        }
        database.update_profile_progress(state)

        current_room = database.get_profile_current_room(self.profile_id)
        self.assertEqual(current_room, "Lab 2001")

    def test_update_profile_progress_increments_play_time(self):
        """Test that update_profile_progress increments play time."""
        state = {
            "profile_id": self.profile_id,
            "current_room": "Corridor",
            "start_time": time() - 5,  # 5 seconds ago
        }
        database.update_profile_progress(state)

        details = database.get_profile_details_by_id(self.profile_id)
        self.assertIsNotNone(details)
        assert details is not None  # Type narrowing for linter
        play_time = details[1]
        self.assertGreaterEqual(play_time, 5)
        self.assertLess(play_time, 10)  # Should be around 5 seconds

    def test_save_player_score_updates_score(self):
        """Test that save_player_score updates the score correctly."""
        database.save_player_score(100.5, self.profile_id)

        details = database.get_profile_details_by_id(self.profile_id)
        self.assertIsNotNone(details)
        assert details is not None  # Type narrowing for linter
        score = details[3]
        self.assertEqual(score, 100.5)

    def test_save_player_score_overwrites_previous_score(self):
        """Test that save_player_score overwrites previous score."""
        database.save_player_score(50.0, self.profile_id)
        database.save_player_score(75.0, self.profile_id)

        details = database.get_profile_details_by_id(self.profile_id)
        self.assertIsNotNone(details)
        assert details is not None  # Type narrowing for linter
        score = details[3]
        self.assertEqual(score, 75.0)


class TestBulkUpdateOperations(unittest.TestCase):
    """Test bulk update operations."""

    def setUp(self):
        """Set up test database with player and profile before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()
        self.player_id = database.create_player("TestPlayer")
        self.profile_id = database.create_profile("TestProfile", "TestPlayer")

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_update_profile_data_updates_all_components(self):
        """Test that update_profile_data updates all components in one transaction."""
        state = {
            "profile_id": self.profile_id,
            "current_room": "Lab 2003",
            "start_time": time() - 10,
            "inventory": ["Key", "Map"],
            "rooms_data": {
                "Corridor": [True, False, True],
                "Lab 2003": [True, False, False],
            },
            "room_state": {"puzzle_solved": 1, "door_opened": 1},
        }
        database.update_profile_data(state)

        # Verify current room
        current_room = database.get_profile_current_room(self.profile_id)
        self.assertEqual(current_room, "Lab 2003")

        # Verify inventory
        inventory = database.get_profile_inventory(self.profile_id)
        self.assertEqual(sorted(inventory), ["Key", "Map"])

        # Verify room statuses
        room_data = database.get_all_room_statuses(self.profile_id)
        self.assertEqual(room_data["Lab 2003"], [True, False, False])

        # Verify room states
        room_states = database.get_profile_room_states(self.profile_id)
        self.assertEqual(room_states, {"puzzle_solved": 1, "door_opened": 1})

        # Verify play time was updated
        details = database.get_profile_details_by_id(self.profile_id)
        self.assertIsNotNone(details)
        assert details is not None  # Type narrowing for linter
        play_time = details[1]
        self.assertGreaterEqual(play_time, 10)

    def test_update_profile_data_handles_none_values(self):
        """Test that update_profile_data handles None values correctly."""
        state = {
            "profile_id": self.profile_id,
            "current_room": "Corridor",
            "start_time": time(),
            "inventory": None,
            "rooms_data": None,
            "room_state": None,
        }

        # Should not raise an error
        database.update_profile_data(state)

        current_room = database.get_profile_current_room(self.profile_id)
        self.assertEqual(current_room, "Corridor")

    def test_update_profile_data_updates_only_provided_fields(self):
        """Test that update_profile_data only updates provided fields."""
        # Set initial inventory
        database.update_profile_inventory(self.profile_id, ["InitialKey"])

        # Update only room and time
        state = {
            "profile_id": self.profile_id,
            "current_room": "Lab 2001",
            "start_time": time(),
        }
        database.update_profile_data(state)

        # Inventory should remain unchanged
        inventory = database.get_profile_inventory(self.profile_id)
        self.assertEqual(inventory, ["InitialKey"])


class TestLoadAndPerformance(unittest.TestCase):
    """Test database performance with large datasets and bulk operations."""

    def setUp(self):
        """Set up test database with player and profile before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()
        self.player_id = database.create_player("LoadTestPlayer")
        self.profile_id = database.create_profile("LoadTestProfile", "LoadTestPlayer")

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_create_many_players(self):
        """Test creating 100 players."""
        player_count = 100
        created_ids = []

        for i in range(player_count):
            player_id = database.create_player(f"Player_{i:03d}")
            created_ids.append(player_id)

        self.assertEqual(len(created_ids), player_count)
        self.assertEqual(len(set(created_ids)), player_count)  # All unique

        all_players = database.get_all_players()
        self.assertEqual(len(all_players), player_count + 1)  # +1 for LoadTestPlayer

    def test_create_many_profiles_per_player(self):
        """Test creating 50 profiles for a single player."""
        profile_count = 50

        for i in range(profile_count):
            database.create_profile(f"Profile_{i:03d}", "LoadTestPlayer")

        profiles = database.get_all_player_profiles("LoadTestPlayer")
        self.assertEqual(len(profiles), profile_count + 1)  # +1 for LoadTestProfile

    def test_large_inventory(self):
        """Test inventory with 100 items."""
        large_inventory = [f"Item_{i:03d}" for i in range(100)]

        database.update_profile_inventory(self.profile_id, large_inventory)
        retrieved = database.get_profile_inventory(self.profile_id)

        self.assertEqual(sorted(retrieved), sorted(large_inventory))
        self.assertEqual(len(retrieved), 100)

    def test_many_room_states(self):
        """Test profile with 50 different room states."""
        many_states = {f"state_{i:03d}": i % 10 for i in range(50)}

        database.update_profile_room_states(self.profile_id, many_states)
        retrieved = database.get_profile_room_states(self.profile_id)

        self.assertEqual(retrieved, many_states)
        self.assertEqual(len(retrieved), 50)

    def test_bulk_update_performance(self):
        """Test performance of bulk update with full game state."""
        start = time()

        state = {
            "profile_id": self.profile_id,
            "current_room": "Lab 2001",
            "start_time": time() - 10,
            "inventory": [f"Item_{i}" for i in range(50)],
            "rooms_data": {f"Room_{i}": [True, False, i % 2 == 0] for i in range(20)},
            "room_state": {f"state_{i}": i for i in range(30)},
        }

        database.update_profile_data(state)
        elapsed = time() - start

        # Verify data was saved
        inventory = database.get_profile_inventory(self.profile_id)
        room_states = database.get_profile_room_states(self.profile_id)

        self.assertEqual(len(inventory), 50)
        self.assertEqual(len(room_states), 30)
        # Should complete in reasonable time (< 1 second for this dataset)
        self.assertLess(elapsed, 1.0)

    def test_repeated_updates_no_memory_leak(self):
        """Test repeated updates don't cause issues."""
        for i in range(50):
            inventory = [f"Item_{i % 10}_{j}" for j in range(5)]
            database.update_profile_inventory(self.profile_id, inventory)

        # Final inventory should be correct
        final = database.get_profile_inventory(self.profile_id)
        self.assertEqual(len(final), 5)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""

    def setUp(self):
        """Set up test database before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_very_long_player_name(self):
        """Test player name with 255 characters."""
        long_name = "A" * 255
        player_id = database.create_player(long_name)

        retrieved_id = database.get_player_by_name(long_name)
        self.assertEqual(player_id, retrieved_id)

    def test_special_characters_in_names(self):
        """Test names with special characters."""
        special_names = [
            "Player'WithApostrophe",
            'Player"WithQuotes',
            "Player--WithDashes",
            "Player;WithSemicolon",
            "Player<>WithBrackets",
            "Player&WithAmpersand",
        ]

        for name in special_names:
            player_id = database.create_player(name)
            self.assertIsNotNone(player_id)
            retrieved = database.get_player_by_name(name)
            self.assertEqual(player_id, retrieved)

    def test_unicode_characters(self):
        """Test unicode characters in names."""
        unicode_names = [
            "玩家",  # Chinese
            "Игрок",  # Russian
            "खिलाड़ी",  # Hindi
            "プレイヤー",  # Japanese
            "🎮Player🎯",  # Emoji
        ]

        for name in unicode_names:
            player_id = database.create_player(name)
            self.assertIsNotNone(player_id)
            retrieved = database.get_player_by_name(name)
            self.assertEqual(player_id, retrieved)

    def test_empty_inventory_operations(self):
        """Test operations with empty inventory."""
        player_id = database.create_player("EmptyPlayer")
        profile_id = database.create_profile("EmptyProfile", "EmptyPlayer")

        # Set empty inventory explicitly
        database.update_profile_inventory(profile_id, [])
        inventory = database.get_profile_inventory(profile_id)
        self.assertEqual(inventory, [])

        # Set then clear
        database.update_profile_inventory(profile_id, ["Item1", "Item2"])
        database.update_profile_inventory(profile_id, [])
        inventory = database.get_profile_inventory(profile_id)
        self.assertEqual(inventory, [])

    def test_item_name_with_spaces_and_special_chars(self):
        """Test item names with various characters."""
        player_id = database.create_player("ItemTestPlayer")
        profile_id = database.create_profile("ItemTestProfile", "ItemTestPlayer")

        special_items = [
            "Key (Golden)",
            "Map - Old & Torn",
            "Password: 1234",
            "Item with 'quotes'",
            "Item_with_underscores_123",
        ]

        database.update_profile_inventory(profile_id, special_items)
        retrieved = database.get_profile_inventory(profile_id)

        self.assertEqual(sorted(retrieved), sorted(special_items))

    def test_negative_state_values(self):
        """Test room states with negative values."""
        player_id = database.create_player("StatePlayer")
        profile_id = database.create_profile("StateProfile", "StatePlayer")

        states = {
            "negative_value": -1,
            "zero_value": 0,
            "positive_value": 1,
            "large_negative": -999999,
            "large_positive": 999999,
        }

        database.update_profile_room_states(profile_id, states)
        retrieved = database.get_profile_room_states(profile_id)

        self.assertEqual(retrieved, states)

    def test_very_long_item_names(self):
        """Test items with very long names."""
        player_id = database.create_player("LongItemPlayer")
        profile_id = database.create_profile("LongItemProfile", "LongItemPlayer")

        long_items = [f"VeryLongItemName_{'X' * 200}_{i}" for i in range(5)]

        database.update_profile_inventory(profile_id, long_items)
        retrieved = database.get_profile_inventory(profile_id)

        self.assertEqual(sorted(retrieved), sorted(long_items))


class TestRealWorldScenarios(unittest.TestCase):
    """Test real-world game scenarios and usage patterns."""

    def setUp(self):
        """Set up test database before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_full_game_session_simulation(self):
        """Simulate a complete game session from start to finish."""
        # Player creates account
        player_id = database.create_player("GamePlayer")
        profile_id = database.create_profile("Adventure", "GamePlayer")

        # Start in corridor
        current_room = database.get_profile_current_room(profile_id)
        self.assertEqual(current_room, "Corridor")

        # Collect items throughout game
        game_inventory = []
        rooms_visited = {}
        room_states = {}

        # Simulate visiting 5 rooms
        rooms = [
            "Classroom 2015",
            "Lab 2001",
            "Lab 2003",
            "Storage Room",
            "Project Room 1",
        ]
        session_start = time()

        for i, room in enumerate(rooms):
            # Update current room
            current_state = {
                "profile_id": profile_id,
                "current_room": room,
                "start_time": session_start,
                "inventory": game_inventory,
                "rooms_data": rooms_visited,
                "room_state": room_states,
            }

            # Add item from room
            game_inventory.append(f"Item_from_{room}")

            # Mark room as visited and completed
            rooms_visited[room] = [True, False, True]

            # Add room-specific states
            room_states[f"{room}_puzzle_solved"] = 1
            room_states[f"{room}_visited_count"] = i + 1

            # Save progress
            database.update_profile_data(current_state)

        # Verify final state
        final_inventory = database.get_profile_inventory(profile_id)
        self.assertEqual(len(final_inventory), 5)

        final_states = database.get_profile_room_states(profile_id)
        self.assertEqual(len(final_states), 10)  # 2 states per room * 5 rooms

        final_room = database.get_profile_current_room(profile_id)
        self.assertEqual(final_room, "Project Room 1")

    def test_multiple_save_load_cycles(self):
        """Test saving and loading game state multiple times."""
        player_id = database.create_player("SaveLoadPlayer")
        profile_id = database.create_profile("SaveLoadProfile", "SaveLoadPlayer")

        # Perform 10 save/load cycles
        for cycle in range(10):
            # Create state
            state = {
                "profile_id": profile_id,
                "current_room": f"Room_{cycle}",
                "start_time": time() - 5,
                "inventory": [f"Item_{cycle}_{i}" for i in range(3)],
                "rooms_data": {f"Room_{cycle}": [True, False, True]},
                "room_state": {f"cycle_{cycle}": cycle},
            }

            # Save
            database.update_profile_data(state)

            # Load and verify
            loaded_inventory = database.get_profile_inventory(profile_id)
            loaded_room = database.get_profile_current_room(profile_id)
            loaded_states = database.get_profile_room_states(profile_id)

            self.assertEqual(len(loaded_inventory), 3)
            self.assertEqual(loaded_room, f"Room_{cycle}")
            self.assertIn(f"cycle_{cycle}", loaded_states)

    def test_player_with_multiple_profiles(self):
        """Test player managing multiple game saves."""
        player_id = database.create_player("MultiProfilePlayer")

        # Create 3 different game saves
        profiles = []
        for i in range(3):
            profile_id = database.create_profile(f"Save{i+1}", "MultiProfilePlayer")
            profiles.append(profile_id)

            # Each profile has different progress
            state = {
                "profile_id": profile_id,
                "current_room": f"Room_{i}",
                "start_time": time() - 10,
                "inventory": [f"Item_{i}_{j}" for j in range(i + 1)],
                "room_state": {f"progress": i * 10},
            }
            database.update_profile_data(state)

        # Verify each profile is independent
        for i, profile_id in enumerate(profiles):
            inventory = database.get_profile_inventory(profile_id)
            self.assertEqual(len(inventory), i + 1)

            room = database.get_profile_current_room(profile_id)
            self.assertEqual(room, f"Room_{i}")

    def test_profile_deletion_cascades(self):
        """Test that deleting a player cascades to profiles."""
        player_id = database.create_player("CascadePlayer")
        profile_id = database.create_profile("CascadeProfile", "CascadePlayer")

        # Add data to profile
        database.update_profile_inventory(profile_id, ["Item1", "Item2"])
        database.update_profile_room_states(profile_id, {"state1": 1})

        # Delete player (should cascade)
        with database.get_db_connection() as (_, cursor):
            cursor.execute("DELETE FROM Players WHERE player_id = ?", (player_id,))

        # Verify profile and related data are gone
        inventory = database.get_profile_inventory(profile_id)
        self.assertEqual(inventory, [])  # Profile doesn't exist anymore

        states = database.get_profile_room_states(profile_id)
        self.assertEqual(states, {})

    def test_concurrent_profile_updates(self):
        """Test updating different aspects of profile independently."""
        player_id = database.create_player("ConcurrentPlayer")
        profile_id = database.create_profile("ConcurrentProfile", "ConcurrentPlayer")

        # Update inventory only
        database.update_profile_inventory(profile_id, ["Item1", "Item2"])

        # Update room states only
        database.update_profile_room_states(profile_id, {"state1": 1, "state2": 2})

        # Update progress only
        state = {
            "profile_id": profile_id,
            "current_room": "New Room",
            "start_time": time() - 5,
        }
        database.update_profile_progress(state)

        # Verify all updates persisted independently
        inventory = database.get_profile_inventory(profile_id)
        self.assertEqual(len(inventory), 2)

        states = database.get_profile_room_states(profile_id)
        self.assertEqual(len(states), 2)

        room = database.get_profile_current_room(profile_id)
        self.assertEqual(room, "New Room")


class TestDataIntegrity(unittest.TestCase):
    """Test data integrity and constraint enforcement."""

    def setUp(self):
        """Set up test database before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_duplicate_profile_name_for_same_player(self):
        """Test that duplicate profile names for same player are rejected."""
        player_id = database.create_player("DupePlayer")
        database.create_profile("Profile1", "DupePlayer")

        with self.assertRaises(sqlite3.IntegrityError):
            database.create_profile("Profile1", "DupePlayer")

    def test_same_profile_name_for_different_players(self):
        """Test that same profile name is allowed for different players."""
        player1_id = database.create_player("Player1")
        player2_id = database.create_player("Player2")

        profile1_id = database.create_profile("Adventure", "Player1")
        profile2_id = database.create_profile("Adventure", "Player2")

        self.assertNotEqual(profile1_id, profile2_id)

    def test_foreign_key_constraint_enforcement(self):
        """Test that foreign keys are properly enforced."""
        # Try to create profile for non-existent player
        with self.assertRaises(ValueError):
            database.create_profile("OrphanProfile", "NonExistentPlayer")

    def test_score_persistence(self):
        """Test that scores are saved and retrieved correctly."""
        player_id = database.create_player("ScorePlayer")
        profile_id = database.create_profile("ScoreProfile", "ScorePlayer")

        # Save various scores
        scores = [100.5, 250.75, 0.0, 999.99]

        for score in scores:
            database.save_player_score(score, profile_id)
            details = database.get_profile_details_by_id(profile_id)
            self.assertIsNotNone(details)
            assert details is not None
            self.assertEqual(details[3], score)

    def test_play_time_accumulation(self):
        """Test that play time accumulates correctly."""
        player_id = database.create_player("TimePlayer")
        profile_id = database.create_profile("TimeProfile", "TimePlayer")

        # Simulate multiple sessions
        for i in range(5):
            state = {
                "profile_id": profile_id,
                "current_room": "Room",
                "start_time": time() - 10,  # 10 seconds per session
            }
            database.update_profile_progress(state)

        # Total play time should be around 50 seconds
        details = database.get_profile_details_by_id(profile_id)
        self.assertIsNotNone(details)
        assert details is not None
        play_time = details[1]
        self.assertGreaterEqual(play_time, 50)
        self.assertLess(play_time, 60)  # Allow some variance


class TestPenaltySystem(unittest.TestCase):
    """Test penalty system operations."""

    def setUp(self):
        """Set up test database before each test."""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_db.name)
        initialize_test_database()

        # Create test player and profile
        self.player_id = database.create_player("TestPlayer")
        self.profile_id = database.create_profile("TestProfile", "TestPlayer")
        
        # Create test state for penalty operations
        self.state = {
            'profile_id': self.profile_id,
            'penalty': 0,
            'current_room': 'Corridor',
            'start_time': time(),
            'inventory': [],
            'rooms_data': {},
            'room_state': {}
        }

    def tearDown(self):
        """Clean up test database after each test."""
        database.DB_PATH = self.original_db_path
        Path(self.temp_db.name).unlink(missing_ok=True)

    def test_get_penalty_default_zero(self):
        """Test that default penalty is zero."""
        penalty = database.get_penalty_from_database(self.profile_id)
        self.assertEqual(penalty, 0)

    def test_add_penalty_increases_total(self):
        """Test that adding penalty increases the total."""
        from utils.score_manager import add_penalty, get_penalty
        add_penalty(50, self.state)
        penalty = get_penalty(self.state)
        self.assertEqual(penalty, 50)
        
        # Save and verify in database
        database.update_profile_data(self.state)
        db_penalty = database.get_penalty_from_database(self.profile_id)
        self.assertEqual(db_penalty, 50)

    def test_add_multiple_penalties_accumulate(self):
        """Test that multiple penalties accumulate."""
        from utils.score_manager import add_penalty, get_penalty
        add_penalty(30, self.state)
        add_penalty(20, self.state)
        add_penalty(10, self.state)
        penalty = get_penalty(self.state)
        self.assertEqual(penalty, 60)

    def test_penalty_clears_when_saved(self):
        """Test that penalty can be updated in database."""
        from utils.score_manager import add_penalty
        add_penalty(100, self.state)
        database.update_profile_data(self.state)
        
        # Reset in state and save
        self.state['penalty'] = 0
        database.update_profile_data(self.state)
        
        penalty = database.get_penalty_from_database(self.profile_id)
        self.assertEqual(penalty, 0)

    def test_penalty_persists_across_connections(self):
        """Test that penalty persists in database."""
        from utils.score_manager import add_penalty
        add_penalty(75, self.state)
        database.update_profile_data(self.state)
        
        # Simulate new connection by fetching from database
        penalty = database.get_penalty_from_database(self.profile_id)
        self.assertEqual(penalty, 75)

    def test_penalty_separate_per_profile(self):
        """Test that penalties are tracked separately per profile."""
        from utils.score_manager import add_penalty
        profile_id_2 = database.create_profile("TestProfile2", "TestPlayer")
        state_2 = {
            'profile_id': profile_id_2,
            'penalty': 0,
            'current_room': 'Corridor',
            'start_time': time(),
            'inventory': [],
            'rooms_data': {},
            'room_state': {}
        }
        
        add_penalty(50, self.state)
        add_penalty(100, state_2)
        database.update_profile_data(self.state)
        database.update_profile_data(state_2)
        
        self.assertEqual(database.get_penalty_from_database(self.profile_id), 50)
        self.assertEqual(database.get_penalty_from_database(profile_id_2), 100)


if __name__ == "__main__":
    unittest.main()
