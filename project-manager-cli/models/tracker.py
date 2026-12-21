"""The Tracker ties users, projects and tasks together and enforces the rules."""

import logging

from .project import Project
from .task import Task
from .user import User

logger = logging.getLogger(__name__)


class NotFoundError(LookupError):
    """Raised when a user, project or task ID does not exist."""


class Tracker:
    """Holds every user and project (tasks live inside their project)."""

    def __init__(self):
        """Start with an empty tracker."""
        self.users = []
        self.projects = []

    # ---------- lookups ----------
    def get_user(self, user_id):
        """Return the user with this ID or raise NotFoundError."""
        for user in self.users:
            if user.id == user_id:
                return user
        raise NotFoundError(f"No user with ID {user_id}.")

    def get_project(self, project_id):
        """Return the project with this ID or raise NotFoundError."""
        for project in self.projects:
            if project.id == project_id:
                return project
        raise NotFoundError(f"No project with ID {project_id}.")

    def get_task(self, task_id):
        """Return the task with this ID or raise NotFoundError."""
        for task in self.all_tasks():
            if task.id == task_id:
                return task
        raise NotFoundError(f"No task with ID {task_id}.")

    def all_tasks(self):
        """Return every task from every project as one flat list."""
        return [task for project in self.projects for task in project.tasks]

    # ---------- users ----------
    def add_user(self, name, email):
        """Create a user; emails must be unique."""
        user = User(name, email)
        if any(existing.email == user.email for existing in self.users):
            # The counter already moved on; roll it back so IDs stay tidy.
            User._next_id = user.id
            raise ValueError(f"A user with email '{user.email}' already exists.")
        self.users.append(user)
        logger.debug("Added %r", user)
        return user

    # ---------- projects ----------
    def add_project(self, user_id, title, description, due_date):
        """Create a project and give it to the user with `user_id`."""
        owner = self.get_user(user_id)
        project = Project(title, description, due_date)
        owner.add_project(project)
        self.projects.append(project)
        logger.debug("Added %r for %r", project, owner)
        return project

    def list_projects(self, user_id=None):
        """Return all projects, or only those owned by `user_id`."""
        if user_id is None:
            return list(self.projects)
        return list(self.get_user(user_id).projects)

    def search_projects(self, query, user_id=None):
        """Find projects whose title or description contains `query`."""
        return [p for p in self.list_projects(user_id) if p.matches(query)]

    def update_project(self, project_id, title=None, description=None, due_date=None):
        """Change any of a project's title, description or due date."""
        if title is None and description is None and due_date is None:
            raise ValueError("Nothing to update: give --title, --description or --due.")
        project = self.get_project(project_id)
        if title is not None:
            project.title = title
        if description is not None:
            project.description = description
        if due_date is not None:
            project.due_date = due_date
        return project

    # ---------- tasks ----------
    def add_task(self, project_id, title, assigned_to_id=None):
        """Create a task in a project, optionally assigned to a user."""
        project = self.get_project(project_id)
        assignee = self.get_user(assigned_to_id) if assigned_to_id is not None else None
        task = Task(title, assigned_to=assignee)
        project.add_task(task)
        logger.debug("Added %r to %r", task, project)
        return task

    def list_tasks(self, project_id=None, status=None, user_id=None):
        """Return tasks, optionally filtered by project, status and/or assignee."""
        tasks = self.get_project(project_id).tasks if project_id is not None \
            else self.all_tasks()
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        if user_id is not None:
            self.get_user(user_id)  # make sure the user exists
            tasks = [t for t in tasks if t.assigned_to and t.assigned_to.id == user_id]
        return list(tasks)

    def assign_task(self, task_id, user_id):
        """Assign an existing task to a user."""
        task = self.get_task(task_id)
        task.assigned_to = self.get_user(user_id)
        return task

    def set_task_status(self, task_id, status):
        """Change a task's status (validated by the Task model)."""
        task = self.get_task(task_id)
        task.status = status
        return task

    def complete_task(self, task_id):
        """Mark a task complete."""
        task = self.get_task(task_id)
        task.complete()
        return task

    # ---------- saving / loading ----------
    def to_dict(self):
        """Turn the whole tracker into plain dictionaries and lists for JSON."""
        return {
            "users": [user.to_dict() for user in self.users],
            "projects": [project.to_dict() for project in self.projects],
            "tasks": [task.to_dict() for task in self.all_tasks()],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a tracker (and all links between objects) from saved data."""
        if not isinstance(data, dict):
            raise ValueError("The data file must contain a JSON object.")
        # Start numbering fresh; each object bumps the counter as it is loaded.
        User.reset_counter()
        Project.reset_counter()
        Task.reset_counter()
        tracker = cls()
        try:
            for item in data.get("users", []):
                tracker.users.append(User(item["name"], item["email"], user_id=item["id"]))
            for item in data.get("projects", []):
                project = Project(item["title"], item.get("description", ""),
                                  item["due_date"], project_id=item["id"])
                tracker.get_user(item["owner_id"]).add_project(project)
                tracker.projects.append(project)
            for item in data.get("tasks", []):
                assignee_id = item.get("assigned_to")
                assignee = tracker.get_user(assignee_id) if assignee_id is not None else None
                task = Task(item["title"], assigned_to=assignee,
                            status=item.get("status", "pending"), task_id=item["id"])
                tracker.get_project(item["project_id"]).add_task(task)
        except (KeyError, TypeError, AttributeError, NotFoundError) as exc:
            raise ValueError(f"Saved data is damaged or incomplete ({exc!r}).") from exc
        return tracker
