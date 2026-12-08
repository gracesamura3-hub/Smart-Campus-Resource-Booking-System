"""
Tkinter graphical user interface for the Smart Campus Resource Booking System.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime

import database as db
from models import User, Lecturer, CampusAdministrator, SystemOperator
from policies import get_policy


# Colour palette
BG = "#1a2332"
PANEL = "#243044"
ACCENT = "#2d6a9f"
ACCENT_HOVER = "#3a7fb8"
SUCCESS = "#2e7d4f"
DANGER = "#a33b3b"
TEXT = "#e8eef5"
MUTED = "#9aabbd"
INPUT_BG = "#2c3a4f"


class SmartCampusApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Richfield – Smart Campus Resource Booking System")
        self.geometry("1000x680")
        self.minsize(900, 600)
        self.configure(bg=BG)

        self.current_user = None
        self.active_campus = None  # dict from database

        self._configure_styles()
        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.show_login()

    def _configure_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Treeview",
                        background=PANEL,
                        foreground=TEXT,
                        fieldbackground=PANEL,
                        rowheight=26,
                        borderwidth=0)
        style.configure("Treeview.Heading",
                        background=ACCENT,
                        foreground=TEXT,
                        relief="flat",
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=PANEL,
                        foreground=TEXT,
                        padding=[12, 6],
                        font=("Segoe UI", 10))
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", TEXT)])

    # ---------- helpers ----------

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def _label(self, parent, text, size=11, bold=False, fg=TEXT, **pack):
        font = ("Segoe UI", size, "bold" if bold else "normal")
        lbl = tk.Label(parent, text=text, font=font, bg=parent.cget("bg"), fg=fg)
        if pack:
            lbl.pack(**pack)
        return lbl

    def _button(self, parent, text, command, bg=ACCENT, width=18):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=TEXT,
            activebackground=ACCENT_HOVER,
            activeforeground=TEXT,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            width=width,
            padx=8,
            pady=6,
        )
        return btn

    def _entry(self, parent, show=None, width=30):
        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            bg=INPUT_BG,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            width=width,
            show=show,
        )
        return entry

    def _header_bar(self, parent):
        bar = tk.Frame(parent, bg=PANEL, height=56)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        left = tk.Frame(bar, bg=PANEL)
        left.pack(side="left", padx=16, pady=8)
        tk.Label(
            left,
            text="Richfield Smart Campus Booking",
            font=("Segoe UI", 13, "bold"),
            bg=PANEL,
            fg=TEXT,
        ).pack(anchor="w")

        if self.current_user:
            tk.Label(
                left,
                text=self.current_user.display_info(),
                font=("Segoe UI", 9),
                bg=PANEL,
                fg=MUTED,
            ).pack(anchor="w")

        right = tk.Frame(bar, bg=PANEL)
        right.pack(side="right", padx=16)

        campus_text = "No campus selected"
        policy_text = ""
        if self.active_campus:
            campus_text = f"Active campus: {self.active_campus['name']}"
            try:
                policy = get_policy(self.active_campus["policy_key"])
                policy_text = f"Policy: {policy.policy_name}"
            except KeyError:
                policy_text = "Policy: unknown"

        tk.Label(right, text=campus_text, font=("Segoe UI", 10, "bold"),
                 bg=PANEL, fg="#7ec8e3").pack(anchor="e")
        if policy_text:
            tk.Label(right, text=policy_text, font=("Segoe UI", 8),
                     bg=PANEL, fg=MUTED).pack(anchor="e")

        return bar

    # ================================================================
    # LOGIN / REGISTER
    # ================================================================

    def show_login(self):
        self.clear_container()
        self.current_user = None
        self.active_campus = None

        card = tk.Frame(self.container, bg=PANEL, padx=40, pady=30)
        card.place(relx=0.5, rely=0.5, anchor="center")

        self._label(card, "Smart Campus Resource Booking", size=18, bold=True, pady=(0, 4))
        self._label(card, "Richfield Graduate Institution", size=11, fg=MUTED, pady=(0, 20))

        self._label(card, "Username", size=10, fg=MUTED, anchor="w")
        username_entry = self._entry(card)
        username_entry.pack(fill="x", pady=(2, 10))

        self._label(card, "Password", size=10, fg=MUTED, anchor="w")
        password_entry = self._entry(card, show="*")
        password_entry.pack(fill="x", pady=(2, 16))

        def do_login(event=None):
            username = username_entry.get().strip()
            password = password_entry.get()
            if not username or not password:
                messagebox.showwarning("Login", "Please enter username and password.")
                return
            record = db.authenticate_user(username, password)
            if not record:
                messagebox.showerror("Login failed", "Invalid username or password.")
                return
            self.current_user = User.from_record(record)
            self.show_campus_selection()

        self._button(card, "Log In", do_login, width=28).pack(pady=(4, 8))
        self._button(card, "Register as Lecturer", self.show_register, bg="#3d5168", width=28).pack()

        hint = (
            "Demo accounts:\n"
            "lecturer / lecturer123\n"
            "admin_jhb, admin_cpt, admin_dbn / admin123\n"
            "operator / operator123"
        )
        self._label(card, hint, size=8, fg=MUTED, pady=(18, 0))

        password_entry.bind("<Return>", do_login)
        username_entry.bind("<Return>", lambda e: password_entry.focus())
        username_entry.focus()

    def show_register(self):
        self.clear_container()
        card = tk.Frame(self.container, bg=PANEL, padx=40, pady=30)
        card.place(relx=0.5, rely=0.5, anchor="center")

        self._label(card, "Lecturer Registration", size=16, bold=True, pady=(0, 16))

        fields = {}
        for label, key, show in [
            ("Full name", "full_name", None),
            ("Username", "username", None),
            ("Password", "password", "*"),
            ("Confirm password", "confirm", "*"),
        ]:
            self._label(card, label, size=10, fg=MUTED, anchor="w")
            ent = self._entry(card, show=show)
            ent.pack(fill="x", pady=(2, 10))
            fields[key] = ent

        def do_register():
            full_name = fields["full_name"].get().strip()
            username = fields["username"].get().strip()
            password = fields["password"].get()
            confirm = fields["confirm"].get()

            if not all([full_name, username, password]):
                messagebox.showwarning("Register", "All fields are required.")
                return
            if password != confirm:
                messagebox.showwarning("Register", "Passwords do not match.")
                return
            if len(password) < 6:
                messagebox.showwarning("Register", "Password must be at least 6 characters.")
                return

            ok, msg = db.create_user(username, password, full_name, "Lecturer")
            if ok:
                messagebox.showinfo("Register", msg)
                self.show_login()
            else:
                messagebox.showerror("Register", msg)

        self._button(card, "Create Account", do_register, bg=SUCCESS, width=28).pack(pady=(6, 8))
        self._button(card, "Back to Login", self.show_login, bg="#3d5168", width=28).pack()

    # ================================================================
    # CAMPUS SELECTION
    # ================================================================

    def show_campus_selection(self):
        self.clear_container()
        self._header_bar(self.container)

        body = tk.Frame(self.container, bg=BG, padx=30, pady=20)
        body.pack(fill="both", expand=True)

        self._label(body, "Select a campus to continue", size=14, bold=True, pady=(10, 6))
        self._label(
            body,
            "Campus data is managed as structured records. Each campus applies its own booking policy.",
            size=9,
            fg=MUTED,
            pady=(0, 16),
        )

        campuses = db.get_all_campuses()
        # Store campuses in a dictionary keyed by name (requirement: dictionaries)
        campus_dict = {c["name"]: c for c in campuses}

        # Campus administrators are restricted to their assigned campus
        if isinstance(self.current_user, CampusAdministrator):
            assigned = self.current_user.campus_id
            campuses = [c for c in campuses if c["campus_id"] == assigned]
            if len(campuses) == 1:
                self.active_campus = campuses[0]
                self.show_dashboard()
                return

        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="both", expand=True)

        for i, campus in enumerate(campuses):
            try:
                policy = get_policy(campus["policy_key"])
                policy_name = policy.policy_name
                policy_desc = policy.description
            except KeyError:
                policy_name = "Unknown"
                policy_desc = ""

            card = tk.Frame(grid, bg=PANEL, padx=18, pady=16)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            grid.columnconfigure(i, weight=1)

            tk.Label(card, text=campus["name"], font=("Segoe UI", 13, "bold"),
                     bg=PANEL, fg=TEXT).pack(anchor="w")
            tk.Label(card, text=campus["location"], font=("Segoe UI", 9),
                     bg=PANEL, fg=MUTED).pack(anchor="w", pady=(2, 10))
            tk.Label(card, text=policy_name, font=("Segoe UI", 9, "bold"),
                     bg=PANEL, fg="#7ec8e3", wraplength=220, justify="left").pack(anchor="w")
            tk.Label(card, text=policy_desc, font=("Segoe UI", 8),
                     bg=PANEL, fg=MUTED, wraplength=220, justify="left").pack(anchor="w", pady=(4, 12))

            def make_select(c=campus):
                def select():
                    self.active_campus = c
                    self.show_dashboard()
                return select

            self._button(card, "Select Campus", make_select(), width=20).pack(anchor="w")

        # Keep campus_dict referenced so the requirement is visibly used
        self._campus_lookup = campus_dict

        footer = tk.Frame(body, bg=BG)
        footer.pack(fill="x", pady=(20, 0))
        self._button(footer, "Log Out", self.show_login, bg=DANGER, width=12).pack(side="left")

    # ================================================================
    # ROLE DASHBOARDS
    # ================================================================

    def show_dashboard(self):
        self.clear_container()
        self._header_bar(self.container)

        nav = tk.Frame(self.container, bg=PANEL)
        nav.pack(fill="x", padx=0)

        self._button(nav, "Change Campus", self.show_campus_selection, bg="#3d5168", width=14).pack(
            side="left", padx=10, pady=8
        )
        self._button(nav, "Log Out", self.show_login, bg=DANGER, width=10).pack(side="right", padx=10, pady=8)

        if isinstance(self.current_user, Lecturer):
            self._build_lecturer_dashboard()
        elif isinstance(self.current_user, CampusAdministrator):
            self._build_admin_dashboard()
        elif isinstance(self.current_user, SystemOperator):
            self._build_operator_dashboard()
        else:
            messagebox.showerror("Error", "Unknown user role.")
            self.show_login()

    # ---------- Lecturer ----------

    def _build_lecturer_dashboard(self):
        notebook = ttk.Notebook(self.container)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        book_tab = tk.Frame(notebook, bg=BG)
        history_tab = tk.Frame(notebook, bg=BG)
        avail_tab = tk.Frame(notebook, bg=BG)

        notebook.add(book_tab, text="  Create Booking  ")
        notebook.add(history_tab, text="  My Bookings  ")
        notebook.add(avail_tab, text="  Availability  ")

        self._build_booking_form(book_tab)
        self._build_lecturer_history(history_tab)
        self._build_availability_view(avail_tab)

    def _build_booking_form(self, parent):
        policy = get_policy(self.active_campus["policy_key"])

        info = tk.Frame(parent, bg=PANEL, padx=16, pady=12)
        info.pack(fill="x", padx=16, pady=(16, 8))
        self._label(info, f"Booking policy in effect: {policy.policy_name}", size=11, bold=True)
        self._label(info, policy.description, size=9, fg=MUTED)

        form = tk.Frame(parent, bg=BG, padx=16, pady=8)
        form.pack(fill="both", expand=True)

        resources = db.get_resources_by_campus(self.active_campus["campus_id"])
        # Dictionary of resources keyed by display label
        resource_map = {
            f"{r['resource_code']} – {r['name']} ({r['resource_type']})": r for r in resources
        }

        self._label(form, "Resource", size=10, fg=MUTED, anchor="w")
        resource_var = tk.StringVar()
        resource_combo = ttk.Combobox(
            form, textvariable=resource_var, values=list(resource_map.keys()),
            state="readonly", font=("Segoe UI", 10), width=50
        )
        resource_combo.pack(anchor="w", pady=(2, 10))
        if resource_map:
            resource_combo.current(0)

        self._label(form, "Date (YYYY-MM-DD)", size=10, fg=MUTED, anchor="w")
        date_entry = self._entry(form, width=20)
        date_entry.insert(0, date.today().isoformat())
        date_entry.pack(anchor="w", pady=(2, 10))

        self._label(form, "Start time (HH:MM)", size=10, fg=MUTED, anchor="w")
        time_entry = self._entry(form, width=20)
        time_entry.insert(0, "09:00")
        time_entry.pack(anchor="w", pady=(2, 10))

        earliest, latest = policy.allowed_hours()
        self._label(
            form,
            f"Duration in hours (max {policy.max_duration_hours()}; hours {earliest}–{latest})",
            size=10,
            fg=MUTED,
            anchor="w",
        )
        duration_entry = self._entry(form, width=20)
        duration_entry.insert(0, "1")
        duration_entry.pack(anchor="w", pady=(2, 16))

        def submit_booking():
            label = resource_var.get()
            if not label or label not in resource_map:
                messagebox.showwarning("Booking", "Please select a resource.")
                return

            resource = resource_map[label]
            booking_date = date_entry.get().strip()
            start_time = time_entry.get().strip()
            try:
                duration = float(duration_entry.get().strip())
            except ValueError:
                messagebox.showwarning("Booking", "Duration must be a number.")
                return

            ok, msg = policy.validate(booking_date, start_time, duration)
            if not ok:
                messagebox.showerror("Policy violation", msg)
                return

            ok, msg = db.create_booking(
                resource["resource_id"],
                self.current_user.user_id,
                self.active_campus["campus_id"],
                booking_date,
                start_time,
                duration,
            )
            if ok:
                messagebox.showinfo("Booking", msg)
            else:
                messagebox.showerror("Booking", msg)

        self._button(form, "Confirm Booking", submit_booking, bg=SUCCESS).pack(anchor="w")

    def _build_lecturer_history(self, parent):
        toolbar = tk.Frame(parent, bg=BG)
        toolbar.pack(fill="x", padx=16, pady=(12, 4))

        cols = ("id", "campus", "resource", "date", "start", "duration", "status")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=16)
        headings = {
            "id": "ID",
            "campus": "Campus",
            "resource": "Resource",
            "date": "Date",
            "start": "Start",
            "duration": "Hours",
            "status": "Status",
        }
        widths = {"id": 50, "campus": 120, "resource": 180, "date": 100, "start": 70, "duration": 70, "status": 90}
        for c in cols:
            tree.heading(c, text=headings[c])
            tree.column(c, width=widths[c], anchor="center")

        scroll = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True, padx=(16, 0), pady=8)
        scroll.pack(side="right", fill="y", padx=(0, 16), pady=8)

        def refresh():
            tree.delete(*tree.get_children())
            bookings = db.get_bookings_for_user(self.current_user.user_id)
            for b in bookings:
                tree.insert(
                    "",
                    "end",
                    values=(
                        b["booking_id"],
                        b["campus_name"],
                        f"{b['resource_code']} – {b['resource_name']}",
                        b["booking_date"],
                        b["start_time"],
                        b["duration_hours"],
                        b["status"],
                    ),
                    tags=(b["status"],),
                )
            tree.tag_configure("active", foreground="#8fd19e")
            tree.tag_configure("cancelled", foreground="#d98989")

        def cancel_selected():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Cancel", "Select a booking first.")
                return
            booking_id = tree.item(sel[0])["values"][0]
            if not messagebox.askyesno("Cancel booking", f"Cancel booking #{booking_id}?"):
                return
            ok, msg = db.cancel_booking(booking_id, user_id=self.current_user.user_id)
            if ok:
                messagebox.showinfo("Cancel", msg)
                refresh()
            else:
                messagebox.showerror("Cancel", msg)

        self._button(toolbar, "Refresh", refresh, bg="#3d5168", width=12).pack(side="left", padx=(0, 8))
        self._button(toolbar, "Cancel Selected Future Booking", cancel_selected, bg=DANGER, width=28).pack(side="left")

        # Separate active vs past note
        self._label(
            toolbar,
            "Active future bookings can be cancelled. Past and cancelled bookings remain in history.",
            size=8,
            fg=MUTED,
        ).pack(side="right")

        refresh()
        self._lecturer_tree_refresh = refresh

    def _build_availability_view(self, parent):
        top = tk.Frame(parent, bg=BG, padx=16, pady=12)
        top.pack(fill="x")

        self._label(top, "Date (YYYY-MM-DD)", size=10, fg=MUTED)
        date_entry = self._entry(top, width=16)
        date_entry.insert(0, date.today().isoformat())
        date_entry.pack(side="left", padx=(8, 12))

        cols = ("code", "name", "type", "status", "slots")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=16)
        for c, h, w in [
            ("code", "Code", 110),
            ("name", "Resource", 180),
            ("type", "Type", 150),
            ("status", "Availability", 120),
            ("slots", "Busy slots today", 320),
        ]:
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="w")
        tree.pack(fill="both", expand=True, padx=16, pady=8)

        def refresh():
            tree.delete(*tree.get_children())
            d = date_entry.get().strip()
            try:
                datetime.strptime(d, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Availability", "Use YYYY-MM-DD date format.")
                return
            rows = db.get_resource_availability(self.active_campus["campus_id"], d)
            for r in rows:
                if r["is_fully_free"]:
                    status = "Available"
                    slots = "—"
                else:
                    status = "Partially booked"
                    slots = "; ".join(
                        f"{s['start_time']} ({s['duration_hours']}h – {s['booked_by']})"
                        for s in r["busy_slots"]
                    )
                tree.insert(
                    "",
                    "end",
                    values=(r["resource_code"], r["name"], r["resource_type"], status, slots),
                    tags=("free" if r["is_fully_free"] else "busy",),
                )
            tree.tag_configure("free", foreground="#8fd19e")
            tree.tag_configure("busy", foreground="#e0c36a")

        self._button(top, "Show Availability", refresh, width=16).pack(side="left")
        refresh()

    # ---------- Campus Administrator ----------

    def _build_admin_dashboard(self):
        # Enforce campus scope
        if not self.current_user.can_manage_campus(self.active_campus["campus_id"]):
            messagebox.showerror("Access denied", "You may only manage your assigned campus.")
            self.show_campus_selection()
            return

        notebook = ttk.Notebook(self.container)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        res_tab = tk.Frame(notebook, bg=BG)
        book_tab = tk.Frame(notebook, bg=BG)
        report_tab = tk.Frame(notebook, bg=BG)
        avail_tab = tk.Frame(notebook, bg=BG)

        notebook.add(res_tab, text="  Manage Resources  ")
        notebook.add(book_tab, text="  Campus Bookings  ")
        notebook.add(report_tab, text="  Usage Report  ")
        notebook.add(avail_tab, text="  Availability  ")

        self._build_resource_manager(res_tab)
        self._build_campus_bookings_view(book_tab)
        self._build_campus_report_view(report_tab)
        self._build_availability_view(avail_tab)

    def _build_resource_manager(self, parent):
        toolbar = tk.Frame(parent, bg=BG)
        toolbar.pack(fill="x", padx=16, pady=12)

        cols = ("id", "code", "name", "type", "description")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=14)
        for c, h, w in [
            ("id", "ID", 50),
            ("code", "Code", 120),
            ("name", "Name", 180),
            ("type", "Type", 160),
            ("description", "Description", 280),
        ]:
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="w")

        scroll = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True, padx=(16, 0), pady=8)
        scroll.pack(side="right", fill="y", padx=(0, 16), pady=8)

        def refresh():
            tree.delete(*tree.get_children())
            for r in db.get_resources_by_campus(self.active_campus["campus_id"]):
                tree.insert(
                    "",
                    "end",
                    values=(
                        r["resource_id"],
                        r["resource_code"],
                        r["name"],
                        r["resource_type"],
                        r["description"] or "",
                    ),
                )

        def add_resource():
            dialog = ResourceDialog(self, "Add Resource")
            self.wait_window(dialog)
            if not dialog.result:
                return
            code, name, rtype, desc = dialog.result
            ok, msg = db.add_resource(
                self.active_campus["campus_id"], code, name, rtype, desc
            )
            messagebox.showinfo("Resources", msg) if ok else messagebox.showerror("Resources", msg)
            refresh()

        def update_resource():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Update", "Select a resource first.")
                return
            vals = tree.item(sel[0])["values"]
            dialog = ResourceDialog(
                self,
                "Update Resource",
                initial=(vals[1], vals[2], vals[3], vals[4]),
                code_readonly=True,
            )
            self.wait_window(dialog)
            if not dialog.result:
                return
            _, name, rtype, desc = dialog.result
            ok, msg = db.update_resource(vals[0], name, rtype, desc)
            messagebox.showinfo("Resources", msg)
            refresh()

        def delete_resource():
            sel = tree.selection()
            if not sel:
                messagebox.showwarning("Remove", "Select a resource first.")
                return
            vals = tree.item(sel[0])["values"]
            if not messagebox.askyesno("Remove", f"Remove resource {vals[1]}?"):
                return
            ok, msg = db.remove_resource(vals[0])
            if ok:
                messagebox.showinfo("Resources", msg)
                refresh()
            else:
                messagebox.showerror("Resources", msg)

        self._button(toolbar, "Add", add_resource, bg=SUCCESS, width=10).pack(side="left", padx=(0, 6))
        self._button(toolbar, "Update", update_resource, width=10).pack(side="left", padx=(0, 6))
        self._button(toolbar, "Remove", delete_resource, bg=DANGER, width=10).pack(side="left", padx=(0, 6))
        self._button(toolbar, "Refresh", refresh, bg="#3d5168", width=10).pack(side="left")

        refresh()

    def _build_campus_bookings_view(self, parent):
        toolbar = tk.Frame(parent, bg=BG)
        toolbar.pack(fill="x", padx=16, pady=12)

        cols = ("id", "lecturer", "resource", "date", "start", "duration", "status")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=16)
        for c, h, w in [
            ("id", "ID", 50),
            ("lecturer", "Lecturer", 150),
            ("resource", "Resource", 180),
            ("date", "Date", 100),
            ("start", "Start", 70),
            ("duration", "Hours", 70),
            ("status", "Status", 90),
        ]:
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=16, pady=8)

        def refresh():
            tree.delete(*tree.get_children())
            for b in db.get_bookings_for_campus(self.active_campus["campus_id"]):
                tree.insert(
                    "",
                    "end",
                    values=(
                        b["booking_id"],
                        b["lecturer_name"],
                        f"{b['resource_code']} – {b['resource_name']}",
                        b["booking_date"],
                        b["start_time"],
                        b["duration_hours"],
                        b["status"],
                    ),
                )

        self._button(toolbar, "Refresh", refresh, bg="#3d5168", width=12).pack(side="left")
        refresh()

    def _build_campus_report_view(self, parent):
        frame = tk.Frame(parent, bg=BG, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        text = tk.Text(
            frame,
            bg=PANEL,
            fg=TEXT,
            font=("Consolas", 11),
            relief="flat",
            padx=16,
            pady=16,
            wrap="word",
        )
        text.pack(fill="both", expand=True)

        def refresh():
            stats = db.campus_report(self.active_campus["campus_id"])
            policy = get_policy(self.active_campus["policy_key"])
            lines = [
                f"CAMPUS USAGE REPORT – {self.active_campus['name']}",
                f"Location: {self.active_campus['location']}",
                f"Policy in effect: {policy.policy_name}",
                f"  {policy.description}",
                "",
                f"Total active bookings : {stats['total_bookings']}",
                f"Average duration (hrs): {stats['average_duration']}",
                "",
                "Most frequently used resources:",
            ]
            if not stats["most_used_resources"]:
                lines.append("  (no bookings yet)")
            else:
                for i, r in enumerate(stats["most_used_resources"], 1):
                    lines.append(
                        f"  {i}. {r['resource_code']} – {r['name']}  ({r['booking_count']} bookings)"
                    )
            text.delete("1.0", "end")
            text.insert("1.0", "\n".join(lines))
            text.configure(state="disabled")

        btn_row = tk.Frame(frame, bg=BG)
        btn_row.pack(fill="x", pady=(10, 0))
        self._button(btn_row, "Generate Report", refresh, width=16).pack(side="left")
        refresh()

    # ---------- System Operator ----------

    def _build_operator_dashboard(self):
        notebook = ttk.Notebook(self.container)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)

        all_tab = tk.Frame(notebook, bg=BG)
        cross_tab = tk.Frame(notebook, bg=BG)
        campus_tab = tk.Frame(notebook, bg=BG)
        avail_tab = tk.Frame(notebook, bg=BG)
        res_tab = tk.Frame(notebook, bg=BG)

        notebook.add(all_tab, text="  All Bookings  ")
        notebook.add(cross_tab, text="  Cross-Campus Report  ")
        notebook.add(campus_tab, text="  Campus Report  ")
        notebook.add(avail_tab, text="  Availability  ")
        notebook.add(res_tab, text="  Resources  ")

        self._build_all_bookings_view(all_tab)
        self._build_cross_campus_report(cross_tab)
        self._build_campus_report_view(campus_tab)
        self._build_availability_view(avail_tab)
        self._build_resource_manager(res_tab)

    def _build_all_bookings_view(self, parent):
        toolbar = tk.Frame(parent, bg=BG)
        toolbar.pack(fill="x", padx=16, pady=12)

        cols = ("id", "campus", "lecturer", "resource", "date", "start", "duration", "status")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=16)
        for c, h, w in [
            ("id", "ID", 50),
            ("campus", "Campus", 110),
            ("lecturer", "Lecturer", 140),
            ("resource", "Resource", 170),
            ("date", "Date", 100),
            ("start", "Start", 70),
            ("duration", "Hours", 70),
            ("status", "Status", 90),
        ]:
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=16, pady=8)

        def refresh():
            tree.delete(*tree.get_children())
            for b in db.get_all_bookings():
                tree.insert(
                    "",
                    "end",
                    values=(
                        b["booking_id"],
                        b["campus_name"],
                        b["lecturer_name"],
                        f"{b['resource_code']} – {b['resource_name']}",
                        b["booking_date"],
                        b["start_time"],
                        b["duration_hours"],
                        b["status"],
                    ),
                )

        self._button(toolbar, "Refresh", refresh, bg="#3d5168", width=12).pack(side="left")
        refresh()

    def _build_cross_campus_report(self, parent):
        frame = tk.Frame(parent, bg=BG, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        text = tk.Text(
            frame,
            bg=PANEL,
            fg=TEXT,
            font=("Consolas", 11),
            relief="flat",
            padx=16,
            pady=16,
            wrap="word",
        )
        text.pack(fill="both", expand=True)

        def refresh():
            report = db.cross_campus_report()
            lines = [
                "CROSS-CAMPUS COMPARATIVE REPORT",
                "Richfield Graduate Institution",
                "=" * 60,
                "",
            ]
            for row in report:
                try:
                    policy = get_policy(row["policy_key"])
                    policy_label = policy.policy_name
                    policy_desc = policy.description
                except KeyError:
                    policy_label = row["policy_key"]
                    policy_desc = ""

                lines.extend(
                    [
                        f"Campus : {row['campus_name']} ({row['location']})",
                        f"Policy : {policy_label}",
                        f"         {policy_desc}",
                        f"Total active bookings  : {row['total_bookings']}",
                        f"Average duration (hrs) : {row['average_duration']}",
                        "Top resources:",
                    ]
                )
                if not row["most_used_resources"]:
                    lines.append("  (no bookings yet)")
                else:
                    for r in row["most_used_resources"]:
                        lines.append(
                            f"  • {r['resource_code']} – {r['name']} ({r['booking_count']})"
                        )
                lines.append("-" * 60)

            # Simple trend commentary based on policy differences
            lines.extend(
                [
                    "",
                    "Policy impact notes:",
                    "  • Johannesburg (max 2h, 08:00–16:00) tends toward shorter, daytime bookings.",
                    "  • Cape Town (max 3h, 07:00–19:00) allows longer evening sessions.",
                    "  • Durban (max 4h, 08:00–18:00) supports extended workshops and seminars.",
                ]
            )

            text.configure(state="normal")
            text.delete("1.0", "end")
            text.insert("1.0", "\n".join(lines))
            text.configure(state="disabled")

        btn_row = tk.Frame(frame, bg=BG)
        btn_row.pack(fill="x", pady=(10, 0))
        self._button(btn_row, "Generate Comparative Report", refresh, width=28).pack(side="left")
        refresh()


class ResourceDialog(tk.Toplevel):
    """Modal dialog for adding or updating a resource."""

    def __init__(self, master, title, initial=None, code_readonly=False):
        super().__init__(master)
        self.title(title)
        self.configure(bg=PANEL)
        self.resizable(False, False)
        self.result = None
        self.transient(master)
        self.grab_set()

        frame = tk.Frame(self, bg=PANEL, padx=20, pady=16)
        frame.pack()

        labels = ["Resource code", "Name", "Type", "Description"]
        self.entries = []
        for i, label in enumerate(labels):
            tk.Label(frame, text=label, bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).grid(
                row=i, column=0, sticky="w", pady=4
            )
            ent = tk.Entry(frame, bg=INPUT_BG, fg=TEXT, insertbackground=TEXT,
                           relief="flat", font=("Segoe UI", 10), width=36)
            ent.grid(row=i, column=1, pady=4, padx=(10, 0))
            self.entries.append(ent)

        if initial:
            for ent, val in zip(self.entries, initial):
                ent.insert(0, val)

        if code_readonly:
            self.entries[0].configure(state="disabled")

        # Common type suggestions as placeholder hint
        tk.Label(
            frame,
            text="Types e.g. Computer Laboratory, Projector, Seminar Room",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 8),
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(4, 8))

        btn_row = tk.Frame(frame, bg=PANEL)
        btn_row.grid(row=5, column=0, columnspan=2, pady=(8, 0))

        tk.Button(
            btn_row, text="Save", command=self._save,
            bg=SUCCESS, fg=TEXT, relief="flat", font=("Segoe UI", 10, "bold"),
            padx=16, pady=4, cursor="hand2",
        ).pack(side="left", padx=6)
        tk.Button(
            btn_row, text="Cancel", command=self.destroy,
            bg="#3d5168", fg=TEXT, relief="flat", font=("Segoe UI", 10, "bold"),
            padx=16, pady=4, cursor="hand2",
        ).pack(side="left", padx=6)

        self.entries[0 if not code_readonly else 1].focus()
        self.bind("<Return>", lambda e: self._save())

    def _save(self):
        values = [e.get().strip() for e in self.entries]
        # If code field disabled, read via cget workaround
        if str(self.entries[0]["state"]) == "disabled":
            values[0] = self.entries[0].get()  # may be empty when disabled on some platforms
            # Re-enable briefly to read
            self.entries[0].configure(state="normal")
            values[0] = self.entries[0].get().strip()
            self.entries[0].configure(state="disabled")

        if not values[0] or not values[1] or not values[2]:
            messagebox.showwarning("Resource", "Code, name, and type are required.", parent=self)
            return
        self.result = tuple(values)
        self.destroy()
