#!/usr/bin/env python3
"""
Unit tests for Todo Manager
Demonstrates testing capabilities and best practices
"""

import unittest
import tempfile
import os
from pathlib import Path
from todo import TodoManager


class TestTodoManager(unittest.TestCase):
    """Test cases for TodoManager class"""

    def setUp(self):
        """Create a temporary file for each test"""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.manager = TodoManager(self.temp_file.name)

    def tearDown(self):
        """Clean up temporary file after each test"""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_add_todo(self):
        """Test adding a new todo"""
        todo = self.manager.add("Test task", "high")

        self.assertEqual(todo["task"], "Test task")
        self.assertEqual(todo["priority"], "high")
        self.assertFalse(todo["completed"])
        self.assertEqual(todo["id"], 1)

    def test_add_multiple_todos(self):
        """Test adding multiple todos with auto-incrementing IDs"""
        todo1 = self.manager.add("Task 1")
        todo2 = self.manager.add("Task 2")
        todo3 = self.manager.add("Task 3")

        self.assertEqual(todo1["id"], 1)
        self.assertEqual(todo2["id"], 2)
        self.assertEqual(todo3["id"], 3)

    def test_list_todos(self):
        """Test listing todos"""
        self.manager.add("Task 1")
        self.manager.add("Task 2")
        self.manager.add("Task 3")

        todos = self.manager.list()
        self.assertEqual(len(todos), 3)

    def test_list_excludes_completed(self):
        """Test that list() excludes completed todos by default"""
        todo1 = self.manager.add("Task 1")
        self.manager.add("Task 2")
        self.manager.complete(todo1["id"])

        active_todos = self.manager.list(show_completed=False)
        all_todos = self.manager.list(show_completed=True)

        self.assertEqual(len(active_todos), 1)
        self.assertEqual(len(all_todos), 2)

    def test_complete_todo(self):
        """Test marking a todo as completed"""
        todo = self.manager.add("Test task")
        completed = self.manager.complete(todo["id"])

        self.assertIsNotNone(completed)
        self.assertTrue(completed["completed"])
        self.assertIsNotNone(completed["completed_at"])

    def test_complete_nonexistent_todo(self):
        """Test completing a todo that doesn't exist"""
        result = self.manager.complete(999)
        self.assertIsNone(result)

    def test_delete_todo(self):
        """Test deleting a todo"""
        todo = self.manager.add("Test task")
        result = self.manager.delete(todo["id"])

        self.assertTrue(result)
        self.assertEqual(len(self.manager.list(show_completed=True)), 0)

    def test_delete_nonexistent_todo(self):
        """Test deleting a todo that doesn't exist"""
        result = self.manager.delete(999)
        self.assertFalse(result)

    def test_get_todo(self):
        """Test getting a specific todo by ID"""
        todo = self.manager.add("Test task")
        retrieved = self.manager.get(todo["id"])

        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["task"], "Test task")

    def test_get_nonexistent_todo(self):
        """Test getting a todo that doesn't exist"""
        result = self.manager.get(999)
        self.assertIsNone(result)

    def test_clear_completed(self):
        """Test clearing completed todos"""
        todo1 = self.manager.add("Task 1")
        todo2 = self.manager.add("Task 2")
        self.manager.add("Task 3")

        self.manager.complete(todo1["id"])
        self.manager.complete(todo2["id"])

        count = self.manager.clear_completed()

        self.assertEqual(count, 2)
        self.assertEqual(len(self.manager.list(show_completed=True)), 1)

    def test_stats(self):
        """Test statistics calculation"""
        self.manager.add("Task 1", "high")
        self.manager.add("Task 2", "medium")
        todo3 = self.manager.add("Task 3", "low")
        self.manager.complete(todo3["id"])

        stats = self.manager.stats()

        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["completed"], 1)
        self.assertEqual(stats["pending"], 2)
        self.assertEqual(stats["high_priority"], 1)
        self.assertEqual(stats["medium_priority"], 1)
        self.assertEqual(stats["low_priority"], 0)  # Low priority task is completed

    def test_persistence(self):
        """Test that todos are persisted to file"""
        self.manager.add("Task 1")
        self.manager.add("Task 2")

        # Create a new manager with the same file
        new_manager = TodoManager(self.temp_file.name)
        todos = new_manager.list(show_completed=True)

        self.assertEqual(len(todos), 2)

    def test_empty_file(self):
        """Test loading from an empty/new file"""
        new_temp = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        new_temp.close()
        os.unlink(new_temp.name)  # Delete it so it doesn't exist

        manager = TodoManager(new_temp.name)
        todos = manager.list()

        self.assertEqual(len(todos), 0)

        # Clean up
        if os.path.exists(new_temp.name):
            os.unlink(new_temp.name)

    def test_priority_defaults_to_medium(self):
        """Test that priority defaults to medium if not specified"""
        todo = self.manager.add("Task without priority")
        self.assertEqual(todo["priority"], "medium")


class TestTodoManagerEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions"""

    def setUp(self):
        """Create a temporary file for each test"""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.manager = TodoManager(self.temp_file.name)

    def tearDown(self):
        """Clean up temporary file after each test"""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_empty_task(self):
        """Test adding a todo with empty task"""
        todo = self.manager.add("")
        self.assertEqual(todo["task"], "")

    def test_very_long_task(self):
        """Test adding a very long task"""
        long_task = "A" * 1000
        todo = self.manager.add(long_task)
        self.assertEqual(todo["task"], long_task)

    def test_unicode_task(self):
        """Test adding a task with unicode characters"""
        unicode_task = "买牛奶 🥛 and coffee ☕"
        todo = self.manager.add(unicode_task)
        retrieved = self.manager.get(todo["id"])
        self.assertEqual(retrieved["task"], unicode_task)


def run_tests():
    """Run all tests and return results"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestTodoManager))
    suite.addTests(loader.loadTestsFromTestCase(TestTodoManagerEdgeCases))

    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
