"""The Task model (one project -> many tasks, each assigned to a user)."""

from utils.validators import require_text

VALID_STATUSES = ("pending", "in-progress", "complete")


class Task:
    """A single piece of work that belongs to a project."""

    _next_id = 1  # class attribute: shared ID counter for every Task

    def __init__(self, title, assigned_to=None, status="pending", task_id=None):
        """Create a task. `assigned_to` is a User (or None)."""
        self.title = title
        self.status = status
        self.assigned_to = assigned_to
        self.project = None  # set by Project.add_task
        self.id = task_id if task_id is not None else Task._next_id
        Task._next_id = max(Task._next_id, self.id + 1)

    @classmethod
    def reset_counter(cls):
        """Restart ID numbering at 1 (used before loading data and in tests)."""
        cls._next_id = 1

    @property
    def title(self):
        """The task title."""
        return self._title

    @title.setter
    def title(self, value):
        """Set the title, rejecting empty strings."""
        self._title = require_text(value, "Task title")

    @property
    def status(self):
        """One of 'pending', 'in-progress' or 'complete'."""
        return self._status

    @status.setter
    def status(self, value):
        """Set the status, rejecting anything that is not an allowed value."""
        value = (value or "").strip().lower()
        if value not in VALID_STATUSES:
            allowed = ", ".join(VALID_STATUSES)
            raise ValueError(f"Invalid status '{value}'. Choose one of: {allowed}.")
        self._status = value

    @property
    def is_complete(self):
        """True once the task has been marked complete."""
        return self._status == "complete"

    def complete(self):
        """Mark this task as complete."""
        self.status = "complete"

    def to_dict(self):
        """Return a JSON-friendly dictionary for saving (links are stored as IDs)."""
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "project_id": self.project.id if self.project else None,
            "assigned_to": self.assigned_to.id if self.assigned_to else None,
        }

    def __str__(self):
        """Readable form, e.g. '#3 Write tests [pending]'."""
        return f"#{self.id} {self.title} [{self.status}]"

    def __repr__(self):
        """Developer-friendly form for debugging."""
        return f"Task(id={self.id}, title={self.title!r}, status={self.status!r})"
