import tkinter as tk
from tkinter import ttk, messagebox
from ui.main_window import BG_COLOR, ACCENT_COLOR, TEXT_COLOR, INPUT_BG, BUTTON_BG, BUTTON_FG

class AdminDashboard(tk.Frame):
    def __init__(self, controller):
        super().__init__(controller)
        self.controller = controller
        self.user = controller.current_user
        
        # Background
        if controller.bg_image:
             bg_label = tk.Label(self, image=controller.bg_image)
             bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        container = tk.Frame(self, bg=BG_COLOR)
        container.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)

        # Header
        header_frame = tk.Frame(container, bg=BG_COLOR)
        header_frame.pack(fill="x", pady=(10, 0))
        tk.Label(header_frame, text="ADMINISTRATION PANEL", font=("Helvetica", 18, "bold"), bg=BG_COLOR, fg=ACCENT_COLOR).pack(side="left", padx=20, pady=10)
        tk.Button(header_frame, text="LOGOUT", command=controller.logout, bg="red", fg="white", font=("Helvetica", 10, "bold"), relief="flat").pack(side="right", padx=20)
        
        # Main Content
        content = tk.Frame(container, bg=BG_COLOR)
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Split into Pending Bookings (Left) and Assignment (Right)
        
        # Left Panel
        left_panel = tk.Frame(content, bg=BG_COLOR)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        tk.Label(left_panel, text="PENDING BOOKINGS", font=("Helvetica", 12, "bold"), bg=BG_COLOR, fg=TEXT_COLOR).pack(anchor="w", pady=(0, 10))
        
        columns = ("ID", "Customer", "Pickup", "Dropoff", "Date", "Time")
        self.booking_tree = ttk.Treeview(left_panel, columns=columns, show="headings", style="Treeview")
        for col in columns:
            self.booking_tree.heading(col, text=col.upper())
            self.booking_tree.column(col, width=80)
        self.booking_tree.column("Pickup", width=120)
        self.booking_tree.column("Dropoff", width=120)
            
        self.booking_tree.pack(fill="both", expand=True)
        
        # Right Panel (Driver Selection)
        right_panel = tk.LabelFrame(content, text="ASSIGN DRIVER", font=("Helvetica", 12, "bold"), padx=20, pady=20, bg=BG_COLOR, fg=ACCENT_COLOR, bd=2, relief="groove")
        right_panel.pack(side="right", fill="y")
        
        tk.Label(right_panel, text="SELECT DRIVER:", bg=BG_COLOR, fg=TEXT_COLOR).pack(anchor="w", pady=(0, 5))
        
        self.driver_var = tk.StringVar()
        self.driver_combo = ttk.Combobox(right_panel, textvariable=self.driver_var, state="readonly", font=("Helvetica", 11))
        self.driver_combo.pack(fill="x", pady=15)
        
        tk.Button(right_panel, text="ASSIGN SELECTED", command=self.assign_driver, bg=BUTTON_BG, fg=BUTTON_FG, font=("Helvetica", 11, "bold"), relief="flat", cursor="hand2").pack(fill="x", pady=20)
        
        tk.Button(right_panel, text="REFRESH DATA", command=self.refresh_data, bg="#555", fg="white", font=("Helvetica", 10), relief="flat").pack(fill="x", pady=5)
        
        self.drivers_map = {} # Name -> ID
        self.refresh_data()

    def refresh_data(self):
        # Refresh Bookings
        for item in self.booking_tree.get_children():
            self.booking_tree.delete(item)
            
        bookings = self.controller.db.get_pending_bookings()
        for b in bookings:
            # b: (id, cust_id, driver_id, pickup, dropoff, date, time, status)
            self.booking_tree.insert("", "end", values=(b[0], b[1], b[3], b[4], b[5], b[6]))
            
        # Refresh Drivers
        drivers = self.controller.db.get_drivers()
        self.drivers_map = {f"{d[1]} (#{d[0]})": d[0] for d in drivers}
        self.driver_combo['values'] = list(self.drivers_map.keys())

    def assign_driver(self):
        selected_booking = self.booking_tree.selection()
        if not selected_booking:
            messagebox.showwarning("Warning", "Please select a booking to assign.")
            return
            
        driver_str = self.driver_var.get()
        if not driver_str:
            messagebox.showwarning("Warning", "Please select a driver.")
            return
            
        driver_id = self.drivers_map[driver_str]
        
        # Get Booking Details
        item = self.booking_tree.item(selected_booking[0])
        booking_id = item['values'][0]
        date = item['values'][4]
        time = item['values'][5]
        
        # Check Overlap
        if self.controller.db.check_driver_overlap(driver_id, date, time):
            messagebox.showerror("Conflict Error", "Driver has another booking within 1 hour of this time!")
            return
            
        self.controller.db.assign_driver(booking_id, driver_id)
        messagebox.showinfo("Success", "Driver assigned successfully.")
        self.refresh_data()
