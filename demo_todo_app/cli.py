#!/usr/bin/env python3
"""
CLI interface for Todo Manager
Demonstrates argument parsing and user interface design
"""

import argparse
import sys
from pathlib import Path
from todo import TodoManager


# ANSI color codes for pretty output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def colorize(text: str, color: str) -> str:
    """Add color to text"""
    return f"{color}{text}{Colors.ENDC}"


def print_todo(todo: dict, show_id: bool = True) -> None:
    """Print a single todo item with formatting"""
    status = colorize("✓", Colors.GREEN) if todo["completed"] else colorize("○", Colors.YELLOW)

    priority_colors = {
        "high": Colors.RED,
        "medium": Colors.YELLOW,
        "low": Colors.CYAN
    }
    priority = todo.get("priority", "medium")
    priority_str = colorize(f"[{priority.upper()}]", priority_colors.get(priority, Colors.CYAN))

    task = todo["task"]
    if todo["completed"]:
        task = colorize(task, Colors.BLUE)

    if show_id:
        id_str = colorize(f"#{todo['id']}", Colors.CYAN)
        print(f"  {status} {id_str} {priority_str} {task}")
    else:
        print(f"  {status} {priority_str} {task}")


def cmd_add(manager: TodoManager, args) -> None:
    """Add a new todo"""
    todo = manager.add(args.task, args.priority)
    print(colorize("✓ Added:", Colors.GREEN), f"#{todo['id']} {todo['task']}")


def cmd_list(manager: TodoManager, args) -> None:
    """List todos"""
    todos = manager.list(show_completed=args.all)

    if not todos:
        print(colorize("No todos found!", Colors.YELLOW))
        return

    title = "All Todos:" if args.all else "Active Todos:"
    print(colorize(title, Colors.BOLD))

    for todo in todos:
        print_todo(todo)

    if not args.all:
        stats = manager.stats()
        print(f"\n{colorize('Summary:', Colors.BOLD)} {stats['pending']} active, {stats['completed']} completed")


def cmd_complete(manager: TodoManager, args) -> None:
    """Mark todo as completed"""
    todo = manager.complete(args.id)
    if todo:
        print(colorize("✓ Completed:", Colors.GREEN), f"#{todo['id']} {todo['task']}")
    else:
        print(colorize(f"✗ Todo #{args.id} not found", Colors.RED))
        sys.exit(1)


def cmd_delete(manager: TodoManager, args) -> None:
    """Delete a todo"""
    if manager.delete(args.id):
        print(colorize("✓ Deleted:", Colors.GREEN), f"#{args.id}")
    else:
        print(colorize(f"✗ Todo #{args.id} not found", Colors.RED))
        sys.exit(1)


def cmd_stats(manager: TodoManager, args) -> None:
    """Show statistics"""
    stats = manager.stats()

    print(colorize("📊 Todo Statistics", Colors.BOLD + Colors.HEADER))
    print(f"  Total:     {stats['total']}")
    print(f"  Completed: {colorize(str(stats['completed']), Colors.GREEN)}")
    print(f"  Pending:   {colorize(str(stats['pending']), Colors.YELLOW)}")
    print(f"\n{colorize('By Priority:', Colors.BOLD)}")
    print(f"  High:   {colorize(str(stats['high_priority']), Colors.RED)}")
    print(f"  Medium: {colorize(str(stats['medium_priority']), Colors.YELLOW)}")
    print(f"  Low:    {colorize(str(stats['low_priority']), Colors.CYAN)}")


def cmd_clear(manager: TodoManager, args) -> None:
    """Clear completed todos"""
    count = manager.clear_completed()
    if count > 0:
        print(colorize(f"✓ Cleared {count} completed todo(s)", Colors.GREEN))
    else:
        print(colorize("No completed todos to clear", Colors.YELLOW))


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="A simple but powerful todo list manager",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--file', default='todos.json',
                       help='Path to todos data file (default: todos.json)')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new todo')
    add_parser.add_argument('task', help='Task description')
    add_parser.add_argument('-p', '--priority', choices=['low', 'medium', 'high'],
                           default='medium', help='Task priority (default: medium)')

    # List command
    list_parser = subparsers.add_parser('list', help='List todos')
    list_parser.add_argument('-a', '--all', action='store_true',
                            help='Show completed todos too')

    # Complete command
    complete_parser = subparsers.add_parser('complete', help='Mark todo as completed')
    complete_parser.add_argument('id', type=int, help='Todo ID')

    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete a todo')
    delete_parser.add_argument('id', type=int, help='Todo ID')

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show statistics')

    # Clear command
    clear_parser = subparsers.add_parser('clear', help='Clear completed todos')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Initialize manager
    manager = TodoManager(args.file)

    # Dispatch to command handlers
    commands = {
        'add': cmd_add,
        'list': cmd_list,
        'complete': cmd_complete,
        'delete': cmd_delete,
        'stats': cmd_stats,
        'clear': cmd_clear
    }

    handler = commands.get(args.command)
    if handler:
        handler(manager, args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
