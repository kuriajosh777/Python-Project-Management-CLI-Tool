# Project Manager CLI

A Python Command-Line Interface (CLI) application for managing a simulated multi-user project tracker system. Built with object-oriented design, modular architecture, and local JSON persistence, it lets administrators create and manage users, assign projects, track tasks, and keep all data saved locally.

---

## Features

- **User Management:** Create, list, and manage users with validated attributes (`name`, `email`) using inheritance (`Person` → `User`).
- **Project Management:** Assign projects (`title`, `description`, `due_date`) to specific users and search/display projects by user.
- **Task Tracking:** Add tasks (`title`, `status`, `assigned_to`) to projects, mark them as complete, and manage relationships across users, projects, and tasks.
- **Local File Persistence:** Automatically saves and loads application state via JSON inside `data/`, with error handling for missing or malformed files.
- **Modular Utilities:** Dedicated input validation (`validators.py`) and formatted CLI output (`display.py`).
- **Unit & CLI Testing:** Separate test suites covering models, storage, and CLI commands.

---

## Project Structure

```text
project-manager-cli/
├── main.py                 # CLI entry point (argparse subcommands)
├── requirements.txt        # External Python dependencies
├── README.md               # Project documentation
├── .gitignore              # Git ignore rules
├── data/
│   └── .gitkeep            # Keeps data directory tracked in Git (stores JSON data locally)
├── models/
│   ├── __init__.py         # Package exports
│   ├── person.py           # Base Person class
│   ├── user.py             # User class (inherits from Person)
│   ├── project.py          # Project class
│   ├── task.py             # Task class
│   └── tracker.py          # Tracker coordinator (manages entities & relationships)
├── utils/
│   ├── __init__.py
│   ├── storage.py          # JSON file I/O (load/save with try-except handling)
│   ├── validators.py       # Input validation helpers
│   └── display.py          # Formatted CLI output helpers
└── tests/
    ├── __init__.py
    ├── test_models.py      # Unit tests for OOP models and relationships
    ├── test_storage.py     # Unit tests for JSON persistence
    └── test_cli.py         # Integration tests for CLI commands
```

---

## Requirements & Setup

### Prerequisites
- Python **3.10+**
- `pip` (Python package manager)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/kuriajosh777/Python-Project-Management-CLI-Tool.git
   cd project-manager-cli
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv

   # Windows (Command Prompt / PowerShell)
   venv\Scripts\activate

   # macOS / Linux / WSL
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## Usage (CLI Commands)

Run commands via `python main.py <subcommand> [options]`. Use `--help` to see all supported flags and descriptions:

```bash
python main.py --help
```

### Example Commands

> **Note:** Adjust the exact flags below if your `main.py` uses different option names.

- **Add a user:**
  ```bash
  python main.py add-user --name "Alex" --email "alex@example.com"
  ```
- **Add a project for a user:**
  ```bash
  python main.py add-project --user "Alex" --title "CLI Tool" --description "Build tracker CLI" --due-date "2026-12-31"
  ```
- **List projects:**
  ```bash
  python main.py list-projects
  ```
- **Add a task to a project:**
  ```bash
  python main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to "Alex"
  ```
- **Complete a task:**
  ```bash
  python main.py complete-task --project "CLI Tool" --title "Implement add-task"
  ```

---

## Running Tests

Run the full test suite covering models, storage, and CLI logic from the project root:

```bash
# Using unittest
python -m unittest discover -s tests

# Or using pytest (if installed)
pytest
```

To run an individual test file:
```bash
python -m unittest tests/test_models.py
python -m unittest tests/test_storage.py
python -m unittest tests/test_cli.py
```

---

## Known Issues & Future Improvements

- **Local single-file storage:** Data is persisted locally in JSON under `data/`; concurrent multi-user writes are not supported.
- **Future enhancement:** Migrate persistence to SQLite or PostgreSQL for multi-user concurrency and richer querying.
- **Future enhancement:** Add interactive prompts and due-date reminders.
