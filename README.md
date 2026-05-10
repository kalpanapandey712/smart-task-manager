# Smart Task Manager

A Flask-based task management system with user authentication, task CRUD, real-time updates via Socket.IO, analytics, and a responsive Bootstrap dashboard.

## Features

- User registration and login with Flask-Login
- Task creation, editing, deletion, and status updates
- Task list, priority badges, and status badges
- Real-time notifications and updates via Socket.IO
- Analytics cards and charts for task distribution
- SQLite by default, configurable via `.env`

## Prerequisites

- Python 3.11+ (recommended)
- `pip` package manager
- A virtual environment tool such as `venv`

## Installation

1. Open a terminal in `python project/smart-task-manager`
2. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Create or update `.env` with the following values:

```dotenv
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///app.db
FLASK_APP=app.py
FLASK_ENV=development
```

## Running the application

Start the Flask app using one of these commands:

```powershell
python app.py
```

or with Flask CLI:

```powershell
$env:FLASK_APP='app.py'
$env:FLASK_ENV='development'
python -m flask run --host=127.0.0.1 --port=5000
```

Then open:

```
http://127.0.0.1:5000
```

## Database

The project uses SQLAlchemy for ORM. By default it loads the database URL from `.env`:

- `sqlite:///app.db`

If you want to use PostgreSQL, update `.env` with a valid URL:

```dotenv
DATABASE_URL=postgresql://user:password@localhost/dbname
```

## Project structure

- `app.py` — application entry point
- `config.py` — configuration via environment variables
- `app/__init__.py` — app factory and extension initialization
- `app/models.py` — SQLAlchemy models for users and tasks
- `app/routes/` — route blueprints for auth, tasks, analytics, and main pages
- `app/templates/` — Jinja2 templates for the UI
- `app/static/js/dashboard.js` — dashboard frontend logic
- `requirements.txt` — Python dependencies

## Notes

- The current app uses Socket.IO and Eventlet for real-time updates.
- If templates render empty content, make sure the template files are not empty and the server is restarted.
- Use `python -m py_compile app/routes/tasks.py` to verify changes in the task routes.

## Troubleshooting

- `ERR_CONNECTION_REFUSED`: make sure the server is running and listening on port `5000`
- `ImportError: cannot import name 'User' from 'app.models'`: verify `app/models.py` contains the `User` model
- `Task not added`: check browser console and network tab for `/api/tasks` POST errors

## License

This project is provided as-is for learning and experimentation.
