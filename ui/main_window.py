import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
from database import Database

# Theme Constants
BG_COLOR = "#1e1e1e"      # Dark Grey for cards/containers
ACCENT_COLOR = "#FFD700"  # Taxi Yellow
TEXT_COLOR = "#ffffff"    # White text
INPUT_BG = "#333333"      # Darker input background
BUTTON_BG = "#FFD700"     # Yellow Button
BUTTON_FG = "#000000"     # Black Text on Button
HEADER_FONT = ("Helvetica", 16, "bold")
BODY_FONT = ("Helvetica", 11)

# [OOP] Inheritance: TaxiApp inherits from tk.Tk, making it a window application.
# It gains all properties of a standard Tkinter window.
class TaxiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Taxi Booking System")
        self.geometry("1024x768")
        
        self.configure_styles()
        
        # [OOP] Composition: TaxiApp 'has a' Database instance. 
        # Instead of inheriting, it contains another object to use its functionality.
        self.db = Database()
        self.current_user = None
        self._frame = None
        
        # Load Background Image
        try:
             # Use PIL for robust image loading (PNG/JPG)
             pil_image = Image.open("app_bg.png")
             # Resize to window size (1024x768)
             pil_image = pil_image.resize((1024, 768), Image.Resampling.LANCZOS)
             self.bg_image = ImageTk.PhotoImage(pil_image)
             print("Background image loaded successfully using PIL.")
        except Exception as e:
             print(f"Error loading bg: {e}")
             self.bg_image = None
             
        self.show_login()

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use('clam') # 'clam' allows better color customization usually
        
        # Configure frames/labels
        style.configure("Card.TFrame", background=BG_COLOR, relief="flat")
        style.configure("TLabel", background=BG_COLOR, foreground=TEXT_COLOR, font=BODY_FONT)
        style.configure("Header.TLabel", background=BG_COLOR, foreground=ACCENT_COLOR, font=HEADER_FONT)
        
        # Configure Inputs (Combobox)
        style.map("TCombobox", fieldbackground=[("readonly", INPUT_BG)], selectbackground=[("readonly", INPUT_BG)], foreground=[("readonly", TEXT_COLOR)])
        style.configure("TCombobox", background=ACCENT_COLOR, foreground=TEXT_COLOR, arrowcolor=ACCENT_COLOR)
        
        # Configure Entry (for DateEntry and other ttk.Entries)
        # We use a custom style name to ensure it applies specifically where we want it
        style.configure("Dark.TEntry", fieldbackground=INPUT_BG, foreground=TEXT_COLOR)
        style.map("Dark.TEntry", fieldbackground=[("readonly", INPUT_BG)], foreground=[("readonly", TEXT_COLOR)])
        
        # Also Config default TEntry just in case
        style.configure("TEntry", fieldbackground=INPUT_BG, foreground=TEXT_COLOR)
        
        # Treeview
        style.configure("Treeview", 
                        background=INPUT_BG, 
                        foreground=TEXT_COLOR, 
                        fieldbackground=INPUT_BG,
                        rowheight=25)
        style.configure("Treeview.Heading", 
                        background=BUTTON_BG, 
                        foreground="black", 
                        font=("Helvetica", 10, "bold"))
        style.map("Treeview", background=[('selected', ACCENT_COLOR)], foreground=[('selected', 'black')])

    def switch_frame(self, frame_class, *args, **kwargs):
        """Destroys current frame and replaces it with a new one."""
        new_frame = frame_class(self, *args, **kwargs)
        if self._frame is not None:
            self._frame.destroy()
        self._frame = new_frame
        self._frame.pack(fill="both", expand=True)

    def show_login(self):
        from ui.login_page import LoginPage
        self.switch_frame(LoginPage)

    def show_register(self, role="customer"):
        from ui.register_page import RegisterPage
        self.switch_frame(RegisterPage, role=role)

    def login_success(self, user):
        self.current_user = user
        # user tuple: (id, name, email, password, role, ...)
        role = user[4]
        if role == 'customer':
            from ui.customer_dashboard import CustomerDashboard
            self.switch_frame(CustomerDashboard)
        elif role == 'driver':
            from ui.driver_dashboard import DriverDashboard
            self.switch_frame(DriverDashboard)
        elif role == 'admin':
            from ui.admin_dashboard import AdminDashboard
            self.switch_frame(AdminDashboard)
    
    def logout(self):
        self.current_user = None
        self.show_login()
