"""Terminal output helpers. Uses `rich` for tables when it is installed."""

try:
    from rich.console import Console
    from rich.markup import escape
    from rich.table import Table
    _console = Console()
    HAS_RICH = True
except ImportError:  # the tool still works without rich, just less pretty
    _console = None
    HAS_RICH = False

STATUS_COLOURS = {"pending": "white", "in-progress": "yellow", "complete": "green"}


def _clean(value):
    """Escape rich markup so user text like '[bold]' prints literally."""
    return escape(str(value)) if HAS_RICH else str(value)


def _print_table(title, columns, rows):
    """Print rows as a rich table, or as simple aligned text without rich."""
    if HAS_RICH:
        table = Table(title=title, header_style="bold cyan")
        for column in columns:
            table.add_column(column)
        for row in rows:
            table.add_row(*row)
        _console.print(table)
        return
    print(f"\n{title}")
    widths = [max(len(str(x)) for x in [col] + [r[i] for r in rows])
              for i, col in enumerate(columns)]
    print("  ".join(col.ljust(widths[i]) for i, col in enumerate(columns)))
    for row in rows:
        print("  ".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row)))


def success(message):
    """Print a green confirmation message."""
    if HAS_RICH:
        _console.print(f"[green]✔[/green] {_clean(message)}")
    else:
        print(f"OK: {message}")


def error(message):
    """Print a red error message."""
    if HAS_RICH:
        _console.print(f"[red]Error:[/red] {_clean(message)}")
    else:
        print(f"Error: {message}")


def info(message):
    """Print a plain informational message."""
    if HAS_RICH:
        _console.print(_clean(message))
    else:
        print(message)


def show_users(users):
    """Table of users and how many projects each owns."""
    if not users:
        return info("No users yet. Add one with: python main.py add-user --name ... --email ...")
    rows = [(str(u.id), _clean(u.name), _clean(u.email), str(len(u.projects))) for u in users]
    _print_table("Users", ["ID", "Name", "Email", "Projects"], rows)


def show_projects(projects, title="Projects"):
    """Table of projects with owner, due date and task progress."""
    if not projects:
        return info("No projects found.")
    rows = []
    for p in projects:
        done, total = p.progress
        due = p.due_date.isoformat() + (" (overdue)" if p.is_overdue else "")
        rows.append((str(p.id), _clean(p.title), _clean(p.owner.name if p.owner else "-"),
                     due, f"{done}/{total}"))
    _print_table(title, ["ID", "Title", "Owner", "Due", "Tasks done"], rows)


def show_tasks(tasks, title="Tasks"):
    """Table of tasks with project, assignee and coloured status."""
    if not tasks:
        return info("No tasks found.")
    rows = []
    for t in tasks:
        status = t.status
        if HAS_RICH:
            status = f"[{STATUS_COLOURS[t.status]}]{t.status}[/]"
        rows.append((str(t.id), _clean(t.title), _clean(t.project.title if t.project else "-"),
                     _clean(t.assigned_to.name if t.assigned_to else "unassigned"), status))
    _print_table(title, ["ID", "Title", "Project", "Assigned to", "Status"], rows)


def show_project_detail(project):
    """Full view of one project: summary lines, contributors and its tasks."""
    done, total = project.progress
    info(f"\n{project.title}  (project #{project.id})")
    info(f"Owner:        {project.owner.name if project.owner else '-'}")
    info(f"Due:          {project.due_date.isoformat()}"
         + (" (overdue)" if project.is_overdue else ""))
    info(f"Description:  {project.description or '-'}")
    info(f"Progress:     {done}/{total} tasks complete")
    names = ", ".join(u.name for u in project.contributors) or "none yet"
    info(f"Contributors: {names}")
    show_tasks(project.tasks, title="Tasks in this project")
