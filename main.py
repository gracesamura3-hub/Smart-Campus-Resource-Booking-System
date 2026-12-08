"""
Smart Campus Resource Booking System
Richfield Graduate Institution

Entry point: initialises the SQLite database and launches the Tkinter GUI.
"""

from database import initialise_database
from gui import SmartCampusApp


def main():
    initialise_database()
    app = SmartCampusApp()
    app.mainloop()


if __name__ == "__main__":
    main()
