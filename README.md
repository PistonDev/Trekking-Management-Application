# Trekking Management Application

A web-based **Trekking Management Application** built using Flask, Vue.js, Bootstrap, SQLite, Redis (Memurai), and Celery.

The application provides separate functionality for managing trekkers, treks, bookings, trekking staff, and administrative operations.

---

## Tech Stack

| Technology            | Purpose                           |
| --------------------- | --------------------------------- |
| **Python / Flask**    | Backend and API                   |
| **Vue.js**            | Frontend interactivity            |
| **Bootstrap**         | UI design and responsive layout   |
| **SQLite**            | Database                          |
| **Redis / Memurai**   | Caching and Celery message broker |
| **Celery**            | Background/batch tasks            |
| **Jinja2**            | Flask template entry points       |
| **HTML / JavaScript** | Frontend structure and logic      |

---

## Project Structure

```text
Trekking Management/
│
├── backend/
│   ├── cache.py
│   ├── celery_app.py
│   │
│   ├── models/
|   |   └── idb.py
│   │   └── TrekkDB
│   │
│   ├── routes/
│   │   └── ...
│   │
│   └── tasks/
│       ├── __init__.py
│       └── send_email.py
│
├── static/
│   └── src/
│       └── admin.js
|       └── ...
│
├── templates/
│   ├── admin.html
│   └── ...
│
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

# Requirements

Before running the application, install the following:

* Python 3.12 or compatible Python version
* Memurai Developer
* Git
* A web browser

The application uses **Memurai as the Redis-compatible server on Windows**.

> **Important:** Memurai is not included in this repository. Install Memurai Developer separately from its official distribution.

---

# 1. Clone the Repository

```bash
git clone <repository-url>
cd "Trekking Management"
```

---

# 2. Create a Virtual Environment

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

---

# 3. Install Python Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

---

# 4. Configure Environment Variables

Create a `.env` file in the root directory by copying `.env.example`:

```bash
copy .env.example .env
```

On PowerShell, the equivalent command is:

```powershell
Copy-Item .env.example .env
```

Open `.env` and provide the required configuration values.

### Example configuration

The repository contains `.env.example` as a template.

![Environment Configuration](docs/env.png)

> **Security:** Never commit the actual `.env` file to Git. It may contain credentials or machine-specific configuration. Only `.env.example` should be committed.

---

# 5. Install and Start Memurai

Redis is provided locally through **Memurai Developer**.

Memurai must be installed separately on the Windows system.

After installation, locate the Memurai executable:

```bash
memurai.exe
```

The application uses Redis on the standard local Redis port:

```text
localhost:6379
```

The Celery configuration uses separate Redis databases for different purposes:

```text
Broker:
redis://localhost:6379/0

Result Backend:
redis://localhost:6379/1
```

Here, `/0` and `/1` represent separate Redis database numbers.

---

# 6. Start the Application

Start Flask from the project root:

```bash
python main.py
```

The Flask application starts the required application components, including the Celery integration configured by the project.

Once Flask is running, open the address displayed in the terminal in a web browser.

---

# Application Services

The project uses the following services:

### Flask

Flask handles:

* Application routing
* API endpoints
* Authentication
* Database operations
* Dashboard functionality
* Server-side application logic

Start Flask with:

```bash
python main.py
```

### Vue.js

Vue.js is used for frontend interactivity and dashboard functionality.

The project uses Vue through the frontend JavaScript files rather than requiring a separate Vue build process.

### Bootstrap

Bootstrap is used for:

* Responsive layouts
* Navigation
* Forms
* Cards
* Tables
* Buttons
* Spacing and alignment
* Dashboard UI

### SQLite

The application uses the SQLite database located in:

```text
backend/models/TrekkDB
```

The database is created/managed by the application.

### Redis / Memurai

Memurai provides the Redis-compatible service used by the application for caching and Celery communication.

### Celery

Celery is used for background/batch processing.

The Celery application is configured in:

```text
backend/celery_app.py
```

Background tasks are located in:

```text
backend/tasks/
```

For example:

```text
backend/tasks/send_email.py
```

---

# Running the Complete Application

The normal local startup sequence is:

### Terminal

Start Flask:

```bash
python main.py
```

The application can then be accessed through the Flask server.

---

# Environment File

The repository contains:

```text
.env.example
```

This file demonstrates the configuration required by the application without exposing private credentials.

Create your local configuration with:

```text
.env.example → .env
```

The actual `.env` file is ignored by Git through `.gitignore`.

Do **not** upload:

```text
.env
```

to the repository.

---

# Git-Ignored Files

The project intentionally ignores generated and sensitive files such as:

```text
__pycache__/
*.pyc
*.rdb
.env
```

Redis persistence files such as `dump.rdb` should not be committed to the repository.

---

# Features

The application includes functionality for:

* User registration and login
* Trek management
* Trekker management
* Trekking staff management
* Trek bookings
* Booking status management
* User blacklisting
* Administrative dashboard
* Database-backed application data
* Redis caching
* Celery background tasks
* Email-related background processing
* Responsive Bootstrap interface
* Vue.js dashboard interactivity

---

# Troubleshooting

## Memurai connection error

If the application cannot connect to Redis, make sure Memurai is running:

```bash
memurai.exe
```

Verify that it is listening on:

```text
localhost:6379
```

Then restart the Flask application.

---

## Python package errors

Make sure the virtual environment is activated:

```bash
venv\Scripts\activate
```

Then reinstall the dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment configuration errors

Make sure the root directory contains:

```text
.env
```

and that it was created from:

```text
.env.example
```

Check that all required values have been configured.

---

## Database errors

Make sure the application is being started from the project root:

```bash
python main.py
```

The SQLite database is located at:

```text
backend/models/TrekkDB
```

---

# Development Notes

This project is designed to run locally on Windows.

The required external infrastructure is:

```text
Browser
   │
   ▼
Flask + Vue.js + Bootstrap
   │
   ├── SQLite
   │
   ├── Redis / Memurai
   │
   └── Celery
          │
          └── Background Tasks
```

---

# Security

* Keep `.env` private.
* Do not commit passwords, API keys, or other credentials.
* Use `.env.example` to document required configuration.
* Do not distribute the Memurai executable with this project.
* Keep generated Redis persistence files out of Git.

---

# License

This project was developed as an academic/project submission for a Trekking Management Application.
