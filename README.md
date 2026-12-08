# Smart Campus Resource Booking System

Richfield Graduate Institution desktop app for booking campus resources (rooms, labs, equipment) across Johannesburg, Cape Town, and Durban.

Built with **Python**, **Tkinter**, and **SQLite**.

## Features

- Role-based access: Lecturer, Campus Administrator, System Operator
- Multi-campus booking with campus-specific policies
- Resource availability checks and booking management
- Persistent SQLite storage (created automatically on first run)

## Requirements

- Python 3.10+ (standard library only — no pip packages needed)

## How to run

```bash
python main.py
```

On first launch the app creates `campus_booking.db` and seeds demo campuses, resources, and accounts.

## Demo accounts

| Username    | Password      | Role                   |
|-------------|----------------|------------------------|
| `lecturer`  | `lecturer123`  | Lecturer               |
| `admin_jhb` | `admin123`     | Campus Administrator   |
| `admin_cpt` | `admin123`     | Campus Administrator   |
| `admin_dbn` | `admin123`     | Campus Administrator   |
| `operator`  | `operator123`  | System Operator        |

## Campus booking policies

| Campus        | Max duration | Allowed hours |
|---------------|--------------|---------------|
| Johannesburg  | 2 hours      | 08:00–16:00   |
| Cape Town     | 3 hours      | 07:00–19:00   |
| Durban        | 4 hours      | 08:00–18:00   |

## Project structure

| File           | Purpose                                      |
|----------------|----------------------------------------------|
| `main.py`      | Entry point — sets up DB and starts the GUI  |
| `gui.py`       | Tkinter interface                            |
| `database.py`  | SQLite persistence and seeding               |
| `models.py`    | User/resource OOP models and permissions     |
| `policies.py`  | Campus-specific booking rules                |
