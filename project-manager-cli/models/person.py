"""Base class for anyone who appears in the tracker."""

from utils.validators import require_text, validate_email


class Person:
    """A person with a name and an email address.

    `User` inherits from this class, so name/email validation lives in one place.
    """

    def __init__(self, name, email):
        """Create a person; the property setters validate both values."""
        self.name = name
        self.email = email

    @property
    def name(self):
        """The person's display name."""
        return self._name

    @name.setter
    def name(self, value):
        """Set the name, rejecting empty strings."""
        self._name = require_text(value, "Name")

    @property
    def email(self):
        """The person's email address (always stored lower-case)."""
        return self._email

    @email.setter
    def email(self, value):
        """Set the email, rejecting anything that does not look like an address."""
        self._email = validate_email(value)

    def __str__(self):
        """Readable form used when printing to the terminal."""
        return f"{self.name} <{self.email}>"
