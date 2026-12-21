"""Project Management CLI - entry point.

Run `python main.py --help` to see every command.
"""

import argparse
import logging
import sys

from models import VALID_STATUSES, NotFoundError
from utils import display, storage

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Command handlers. Each takes (tracker, args) and returns True if it changed
# data (so main() knows it has to save).
# ---------------------------------------------------------------------------
def cmd_add_user(tracker, args):
    """add-user: create a new user."""
    user = tracker.add_user(args.name, args.email)
    display.success(f"Added user {user}")
    return True


def cmd_list_users(tracker, args):
    """list-users: show every user."""
    display.show_users(tracker.users)
    return False


def cmd_add_project(tracker, args):
    """add-project: create a project for a user."""
    project = tracker.add_project(args.user, args.title, args.description, args.due)
    display.success(f"Added project {project} for {project.owner.name}")
    return True


def cmd_list_projects(tracker, args):
    """list-projects: show all projects, or one user's projects."""
    projects = tracker.list_projects(args.user)
    title = f"Projects for {tracker.get_user(args.user).name}" if args.user else "Projects"
    display.show_projects(projects, title)
    return False


def cmd_search_projects(tracker, args):
    """search-projects: find projects by text in the title/description."""
    results = tracker.search_projects(args.query, args.user)
    display.show_projects(results, f"Projects matching '{args.query}'")
    return False


def cmd_show_project(tracker, args):
    """show-project: full details and tasks of one project."""
    display.show_project_detail(tracker.get_project(args.project))
    return False


def cmd_update_project(tracker, args):
    """update-project: change a project's title, description or due date."""
    project = tracker.update_project(args.project, args.title, args.description, args.due)
    display.success(f"Updated project {project}")
    return True


def cmd_add_task(tracker, args):
    """add-task: add a task to a project (optionally assigned to a user)."""
    task = tracker.add_task(args.project, args.title, args.assign)
    display.success(f"Added task {task} to '{task.project.title}'")
    return True


def cmd_list_tasks(tracker, args):
    """list-tasks: show tasks, optionally filtered."""
    tasks = tracker.list_tasks(args.project, args.status, args.user)
    display.show_tasks(tasks)
    return False


def cmd_assign_task(tracker, args):
    """assign-task: give a task to a user."""
    task = tracker.assign_task(args.task, args.user)
    display.success(f"Task #{task.id} is now assigned to {task.assigned_to.name}")
    return True


def cmd_update_task(tracker, args):
    """update-task: change a task's status."""
    task = tracker.set_task_status(args.task, args.status)
    display.success(f"Task {task}")
    return True


def cmd_complete_task(tracker, args):
    """complete-task: mark a task as complete."""
    task = tracker.complete_task(args.task)
    display.success(f"Completed task {task}")
    return True


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------
def build_parser():
    """Create the argparse parser with all subcommands."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Manage users, projects and tasks from the command line.",
    )
    parser.add_argument("--data-file", help="JSON file to use (default: data/data.json)")
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug logging")
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def add(name, func, help_text):
        """Register one subcommand and link it to its handler."""
        command = sub.add_parser(name, help=help_text, description=help_text)
        command.set_defaults(func=func)
        return command

    p = add("add-user", cmd_add_user, "Create a user")
    p.add_argument("--name", required=True)
    p.add_argument("--email", required=True)

    add("list-users", cmd_list_users, "List all users")

    p = add("add-project", cmd_add_project, "Add a project to a user")
    p.add_argument("--user", type=int, required=True, help="owner's user ID")
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--due", required=True, help="due date, YYYY-MM-DD")

    p = add("list-projects", cmd_list_projects, "List projects (optionally for one user)")
    p.add_argument("--user", type=int, help="only this user's projects")

    p = add("search-projects", cmd_search_projects, "Search projects by title/description")
    p.add_argument("--query", required=True)
    p.add_argument("--user", type=int, help="only search this user's projects")

    p = add("show-project", cmd_show_project, "Show one project with its tasks")
    p.add_argument("--project", type=int, required=True)

    p = add("update-project", cmd_update_project, "Edit a project")
    p.add_argument("--project", type=int, required=True)
    p.add_argument("--title")
    p.add_argument("--description")
    p.add_argument("--due", help="new due date, YYYY-MM-DD")

    p = add("add-task", cmd_add_task, "Add a task to a project")
    p.add_argument("--project", type=int, required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--assign", type=int, help="user ID to assign the task to")

    p = add("list-tasks", cmd_list_tasks, "List tasks (filter by project/status/user)")
    p.add_argument("--project", type=int)
    p.add_argument("--status", choices=VALID_STATUSES)
    p.add_argument("--user", type=int, help="only tasks assigned to this user")

    p = add("assign-task", cmd_assign_task, "Assign a task to a user")
    p.add_argument("--task", type=int, required=True)
    p.add_argument("--user", type=int, required=True)

    p = add("update-task", cmd_update_task, "Change a task's status")
    p.add_argument("--task", type=int, required=True)
    p.add_argument("--status", required=True, choices=VALID_STATUSES)

    p = add("complete-task", cmd_complete_task, "Mark a task complete")
    p.add_argument("--task", type=int, required=True)

    return parser


def main(argv=None):
    """Parse arguments, run the chosen command, save if needed. Returns an exit code."""
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING,
                        format="%(levelname)s %(name)s: %(message)s")
    path = args.data_file or storage.default_data_path()
    logger.debug("Using data file %s", path)
    try:
        tracker = storage.load_tracker(path)
        if args.func(tracker, args):
            storage.save_tracker(tracker, path)
    except (ValueError, NotFoundError, storage.StorageError) as exc:
        display.error(str(exc))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
