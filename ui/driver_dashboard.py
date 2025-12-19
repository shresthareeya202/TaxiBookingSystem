import tkinter as tk
from tkinter import ttk, messagebox
from ui.main_window import BG_COLOR, ACCENT_COLOR, TEXT_COLOR, INPUT_BG, BUTTON_BG, BUTTON_FG

class DriverDashboard(tk.Frame):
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
        tk.Label(header_frame, text=f"DRIVER PORTAL: {self.user[1].upper()}", font=("Helvetica", 18, "bold"), bg=BG_COLOR, fg=ACCENT_COLOR).pack(side="left", padx=20, pady=10)
        tk.Button(header_frame, text="LOGOUT", command=controller.logout, bg="red", fg="white", font=("Helvetica", 10, "bold"), relief="flat").pack(side="right", padx=20)
        
        # Main Content
        content = tk.Frame(container, bg=BG_COLOR)
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        lbl = tk.Label(content, text="ASSIGNED TRIPS", font=("Helvetica", 12, "bold"), bg=BG_COLOR, fg=TEXT_COLOR)
        lbl.pack(anchor="w", pady=(0, 10))
        
        # Bookings List
        columns = ("ID", "Pickup", "Dropoff", "Date", "Time", "Status")
        self.tree = ttk.Treeview(content, columns=columns, show="headings", style="Treeview")
        for col in columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=100)
            
        self.tree.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(content, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.refresh_trips()

    def refresh_trips(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        trips = self.controller.db.get_driver_trips(self.user[0])
        for t in trips:
            # t: (id, cust_id, driver_id, pickup, dropoff, date, time, status)
            self.tree.insert("", "end", values=(t[0], t[3], t[4], t[5], t[6], t[7]))
