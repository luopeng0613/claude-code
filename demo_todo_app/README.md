# Todo Manager CLI

A beautiful and functional command-line todo list application built with Python. This project demonstrates best practices in software development including clean code architecture, comprehensive testing, and user-friendly CLI design.

## Features

- **Full CRUD Operations**: Add, list, complete, delete todos
- **Priority Levels**: Organize tasks by high, medium, or low priority
- **Persistent Storage**: Todos are saved to a JSON file
- **Beautiful CLI**: Color-coded output with intuitive interface
- **Statistics**: Track your productivity with detailed stats
- **Comprehensive Tests**: Full unit test coverage
- **Unicode Support**: Works with any language and emojis

## Installation

No external dependencies required! Just Python 3.6+

```bash
# Make the CLI executable
chmod +x cli.py

# Or run with python
python3 cli.py
```

## Quick Start

```bash
# Add a new todo
python3 cli.py add "Buy groceries" -p high

# List active todos
python3 cli.py list

# Mark todo #1 as completed
python3 cli.py complete 1

# Show all todos (including completed)
python3 cli.py list --all

# View statistics
python3 cli.py stats

# Delete a todo
python3 cli.py delete 2

# Clear all completed todos
python3 cli.py clear
```

## Usage

### Add a Todo

```bash
python3 cli.py add "Task description" [-p PRIORITY]
```

Priority options: `low`, `medium` (default), `high`

Examples:
```bash
python3 cli.py add "Review pull requests" -p high
python3 cli.py add "Update documentation"
python3 cli.py add "Refactor old code" -p low
```

### List Todos

```bash
python3 cli.py list [-a/--all]
```

- Without flags: Shows only active (incomplete) todos
- With `--all`: Shows all todos including completed ones

### Complete a Todo

```bash
python3 cli.py complete ID
```

Example:
```bash
python3 cli.py complete 1
```

### Delete a Todo

```bash
python3 cli.py delete ID
```

Example:
```bash
python3 cli.py delete 3
```

### View Statistics

```bash
python3 cli.py stats
```

Shows:
- Total todos
- Completed count
- Pending count
- Breakdown by priority level

### Clear Completed Todos

```bash
python3 cli.py clear
```

Removes all completed todos from your list.

## Custom Data File

By default, todos are stored in `todos.json`. You can specify a custom file:

```bash
python3 cli.py --file /path/to/custom.json list
python3 cli.py --file /path/to/custom.json add "Custom todo"
```

## Running Tests

```bash
python3 test_todo.py
```

The test suite includes:
- 20+ comprehensive unit tests
- Edge case testing
- Unicode support verification
- Persistence testing

## Project Structure

```
demo_todo_app/
├── todo.py          # Core TodoManager class (CRUD operations)
├── cli.py           # Command-line interface
├── test_todo.py     # Unit tests
└── README.md        # This file
```

## Code Highlights

### Clean Architecture
- Separation of concerns: business logic vs UI
- Single responsibility principle
- Easily testable components

### Data Persistence
- JSON-based storage
- Automatic file creation
- Graceful error handling

### User Experience
- Color-coded output
- Clear status indicators (✓ for completed, ○ for active)
- Priority highlighting
- Helpful error messages

### Testing
- 100% coverage of core functionality
- Edge cases and error conditions
- Integration tests for persistence

## Example Session

```bash
$ python3 cli.py add "Write unit tests" -p high
✓ Added: #1 Write unit tests

$ python3 cli.py add "Update README"
✓ Added: #2 Update README

$ python3 cli.py list
Active Todos:
  ○ #1 [HIGH] Write unit tests
  ○ #2 [MEDIUM] Update README

Summary: 2 active, 0 completed

$ python3 cli.py complete 1
✓ Completed: #1 Write unit tests

$ python3 cli.py stats
📊 Todo Statistics
  Total:     2
  Completed: 1
  Pending:   1

By Priority:
  High:   0
  Medium: 1
  Low:    0
```

## Technical Details

### Data Structure

Each todo is stored as a JSON object:

```json
{
  "id": 1,
  "task": "Task description",
  "priority": "medium",
  "completed": false,
  "created_at": "2025-11-12T10:30:00.000000",
  "completed_at": null
}
```

### Color Codes

- **Green**: Completed items, success messages
- **Yellow**: Active items, pending status
- **Red**: High priority items, errors
- **Cyan**: Low priority items, IDs
- **Blue**: Completed task text

## Contributing

This is a demonstration project, but feel free to:
- Add new features
- Improve the UI
- Enhance test coverage
- Optimize performance

## License

This is a demo project created by Claude Code. Use it however you like!

## About

This application was built to demonstrate Claude Code's capabilities in:
- Software architecture and design
- Python programming
- CLI development
- Unit testing
- Documentation
- Git workflow

Created with Claude Code - The AI-powered coding assistant.
