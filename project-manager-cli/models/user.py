"""The User model (one user -> many projects)."""

from .person import Person


class User(Person):
    """A team member who owns projects and can be assigned tasks."""

    _next_id = 1  # class attribute: shared ID counter for every User

    def __init__(self, name, email, user_id=None):
        """Create a user. Pass `user_id` only when loading saved data."""
        super().__init__(name, email)
        self.id = user_id if user_id is not None else User._next_id
        # Keep the counter ahead of every ID we have seen so IDs never repeat.
        User._next_id = max(User._next_id, self.id + 1)
        self.projects = []

    @classmethod
    def reset_counter(cls):
        """Restart ID numbering at 1 (used before loading data and in tests)."""
        cls._next_id = 1

    def add_project(self, project):
        """Attach a project to this user and make the user its owner."""
        project.owner = self
        self.projects.append(project)

    def to_dict(self):
        """Return a JSON-friendly dictionary for saving."""
        return {"id": self.id, "name": self.name, "email": self.email}

    def __str__(self):
        """Readable form, e.g. '#1 Ada Lovelace <ada@example.com>'."""
        return f"#{self.id} {super().__str__()}"

    def __repr__(self):
        """Developer-friendly form for debugging."""
        return f"User(id={self.id}, name={self.name!r}, email={self.email!r})"
