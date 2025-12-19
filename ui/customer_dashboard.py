import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from ui.main_window import BG_COLOR, ACCENT_COLOR, TEXT_COLOR, INPUT_BG, BUTTON_BG, BUTTON_FG

# [OOP] Inheritance: Inherits from tk.Frame to create a modular UI component.
# This allows the dashboard to be swapped in and out of the main window easily.
class CustomerDashboard(tk.Frame):
    def __init__(self, controller):
        super().__init__(controller)
        self.controller = controller
        self.user = controller.current_user
        
        # Background
        if controller.bg_image:
             bg_label = tk.Label(self, image=controller.bg_image)
             bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Main Container (Semi-transparent imitation)
        container = tk.Frame(self, bg=BG_COLOR)
        container.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.9, relheight=0.9)

        # Header
        header_frame = tk.Frame(container, bg=BG_COLOR)
        header_frame.pack(fill="x", pady=(10, 0))
        tk.Label(header_frame, text=f"WELCOME, {self.user[1].upper()}", font=("Helvetica", 18, "bold"), bg=BG_COLOR, fg=ACCENT_COLOR).pack(side="left", padx=20, pady=10)
        tk.Button(header_frame, text="LOGOUT", command=controller.logout, bg="red", fg="white", font=("Helvetica", 10, "bold"), relief="flat").pack(side="right", padx=20)
        
        # Content
        content = tk.Frame(container, bg=BG_COLOR)
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Booking Form
        form_frame = tk.LabelFrame(content, text="BOOK A TAXI", font=("Helvetica", 12, "bold"), bg=BG_COLOR, fg=TEXT_COLOR, bd=2, relief="groove")
        form_frame.pack(fill="x", pady=10)
        
        # Grid layout for form
        LOCATIONS = [
            "Tribhuvan Int. Airport", "Thamel", "Boudhanath", "Patan Durbar Square", 
            "Bhaktapur Durbar Square", "Swayambhunath", "New Road", "Durbar Marg", 
            "Koteshwor", "Kalanki", "Balaju", "Maharajgunj", "Lazimpat", "Baneshwor"
        ]
        
        # Generate Time Slots (12-hour AM/PM)
        TIME_SLOTS = []
        for h in range(24):
            for m in (0, 30):
                # Convert to 12-hour format
                period = "AM" if h < 12 else "PM"
                h_12 = h if 1 <= h <= 12 else abs(h - 12)
                h_12 = 12 if h_12 == 0 else h_12 # Handle midnight/noon cases if needed, but abs(0-12)=12 handles noon(12pm). h=0 -> 12am
                if h == 0: h_12 = 12
                if h == 12: h_12 = 12
                
                TIME_SLOTS.append(f"{h_12:02d}:{m:02d} {period}")

        tk.Label(form_frame, text="PICKUP LOC:", bg=BG_COLOR, fg=TEXT_COLOR).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.pickup_var = tk.StringVar()
        self.pickup_combo = ttk.Combobox(form_frame, textvariable=self.pickup_var, values=LOCATIONS, state="readonly", font=("Helvetica", 11))
        self.pickup_combo.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        tk.Label(form_frame, text="DROPOFF LOC:", bg=BG_COLOR, fg=TEXT_COLOR).grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.dropoff_var = tk.StringVar()
        self.dropoff_combo = ttk.Combobox(form_frame, textvariable=self.dropoff_var, values=LOCATIONS, state="readonly", font=("Helvetica", 11))
        self.dropoff_combo.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        # DateEntry (Calendar)
        from tkcalendar import DateEntry
        tk.Label(form_frame, text="DATE:", bg=BG_COLOR, fg=TEXT_COLOR).grid(row=0, column=2, padx=10, pady=10, sticky="e")
        self.date_entry = DateEntry(form_frame, width=12, background=ACCENT_COLOR, foreground='black', borderwidth=2, font=("Helvetica", 11), date_pattern='yyyy-mm-dd', style="Dark.TEntry")
        self.date_entry.grid(row=0, column=3, padx=10, pady=10, sticky="ew")

        tk.Label(form_frame, text="TIME:", bg=BG_COLOR, fg=TEXT_COLOR).grid(row=1, column=2, padx=10, pady=10, sticky="e")
        self.time_var = tk.StringVar()
        self.time_combo = ttk.Combobox(form_frame, textvariable=self.time_var, values=TIME_SLOTS, state="readonly", font=("Helvetica", 11))
        self.time_combo.grid(row=1, column=3, padx=10, pady=10, sticky="ew")
        
        form_frame.columnconfigure(1, weight=1)
        form_frame.columnconfigure(3, weight=1)
        
        tk.Button(form_frame, text="BOOK RIDE", command=self.book_taxi, bg=BUTTON_BG, fg=BUTTON_FG, font=("Helvetica", 12, "bold"), relief="flat", cursor="hand2").grid(row=2, column=0, columnspan=4, pady=20, sticky="ew", padx=20)
        
        # Booking History
        list_frame = tk.LabelFrame(content, text="YOUR TRIPS", font=("Helvetica", 12, "bold"), bg=BG_COLOR, fg=TEXT_COLOR, bd=2, relief="groove")
        list_frame.pack(fill="both", expand=True, pady=10)
        
        columns = ("ID", "Pickup", "Dropoff", "Date", "Time", "Status", "Driver")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", style="Treeview")
        for col in columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=100)
            
        self.tree.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        tk.Button(list_frame, text="CANCEL SELECTION", command=self.cancel_booking, bg="red", fg="white", font=("Helvetica", 10, "bold"), relief="flat").pack(anchor="e", pady=5)
        
        self.refresh_bookings()

    def book_taxi(self):
        pickup = self.pickup_var.get()
        dropoff = self.dropoff_var.get()
        date = self.date_entry.get_date().strftime("%Y-%m-%d") # Get string from date object
        time = self.time_var.get()
        
        if not (pickup and dropoff and date and time):
            messagebox.showwarning("Warning", "All fields are required")
            return
            
        self.controller.db.create_booking(self.user[0], pickup, dropoff, date, time)
        messagebox.showinfo("Success", "Taxi booked successfully!")
        self.refresh_bookings()
        
    def refresh_bookings(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        bookings = self.controller.db.get_customer_bookings(self.user[0])
        for b in bookings:
            # b: (id, cust_id, driver_id, pickup, dropoff, date, time, status)
            # We want to show Driver Name instead of ID if possible, but DB returns ID.
            # For simplicity, keeping it as is locally or fetching driver name.
            # Let's just show basic info
            driver_info = f"Driver #{b[2]}" if b[2] else "Unassigned"
            self.tree.insert("", "end", values=(b[0], b[3], b[4], b[5], b[6], b[7], driver_info))

    def cancel_booking(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a booking to cancel")
            return
        
        item = self.tree.item(selected[0])
        booking_id = item['values'][0]
        status = item['values'][5]
        
        if status == "Cancelled":
            messagebox.showinfo("Info", "Booking is already cancelled")
            return
            
        self.controller.db.cancel_booking(booking_id)
        messagebox.showinfo("Success", "Booking cancelled")
        self.refresh_bookings()
