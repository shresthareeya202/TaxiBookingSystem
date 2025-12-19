import tkinter as tk
from tkinter import ttk, messagebox
from ui.main_window import BG_COLOR, ACCENT_COLOR, TEXT_COLOR, INPUT_BG, BUTTON_BG, BUTTON_FG

# [OOP] Abstraction/Modularity: Each UI screen is a separate class handling its own layout and logic.
class LoginPage(tk.Frame):
    def __init__(self, controller):
        super().__init__(controller)
        self.controller = controller
        
        # Background
        if controller.bg_image:
             bg_label = tk.Label(self, image=controller.bg_image)
             bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Center Card Frame (Dark Theme)
        card = tk.Frame(self, bg=BG_COLOR, padx=30, pady=30, relief="flat", bd=0)
        card.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        tk.Label(card, text="TAXI BOOKING SYSTEM", font=("Helvetica", 24, "bold"), bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=(0, 20))
        tk.Label(card, text="LOGIN", font=("Helvetica", 14, "bold"), bg=BG_COLOR, fg=TEXT_COLOR).pack(pady=(0, 20))
        
        # Role Selection
        tk.Label(card, text="I am a:", bg=BG_COLOR, fg=TEXT_COLOR, font=("Helvetica", 10)).pack(anchor="w")
        self.role_var = tk.StringVar(value="Customer")
        self.role_combo = ttk.Combobox(card, textvariable=self.role_var, values=["Customer", "Driver", "Admin"], state="readonly", font=("Helvetica", 11))
        self.role_combo.pack(fill="x", pady=(0, 15))
        
        # Email
        tk.Label(card, text="Email", bg=BG_COLOR, fg=TEXT_COLOR, font=("Helvetica", 10)).pack(anchor="w")
        self.email_entry = tk.Entry(card, bg=INPUT_BG, fg=TEXT_COLOR, insertbackground="white", font=("Helvetica", 11), relief="flat", bd=5)
        self.email_entry.pack(fill="x", pady=(0, 15))
        
        # Password
        tk.Label(card, text="Password", bg=BG_COLOR, fg=TEXT_COLOR, font=("Helvetica", 10)).pack(anchor="w")
        self.password_entry = tk.Entry(card, show="*", bg=INPUT_BG, fg=TEXT_COLOR, insertbackground="white", font=("Helvetica", 11), relief="flat", bd=5)
        self.password_entry.pack(fill="x", pady=(0, 25))
        
        # Buttons
        tk.Button(card, text="LOGIN", command=self.login, width=20, bg=BUTTON_BG, fg=BUTTON_FG, font=("Helvetica", 11, "bold"), activebackground=ACCENT_COLOR, relief="flat", cursor="hand2").pack(pady=10, fill="x")
        
        tk.Label(card, text="New here?", bg=BG_COLOR, fg=TEXT_COLOR, font=("Helvetica", 9)).pack(pady=(10, 0))
        tk.Button(card, text="Create Account", command=self.register_action, bg=BG_COLOR, fg=ACCENT_COLOR, font=("Helvetica", 10, "underline"), relief="flat", activebackground=BG_COLOR, activeforeground="white", cursor="hand2", bd=0).pack()

    def register_action(self):
        role = self.role_var.get().lower()
        self.controller.show_register(role=role)

    def login(self):
        email = self.email_entry.get()
        password = self.password_entry.get()
        role = self.role_var.get().lower()
        
        user = self.controller.db.check_login(email, password)
        if user:
            # Check if role matches
            if user[4] != role:
                 messagebox.showerror("Error", f"Credentials correct but account is {user[4]}, not {role}")
                 return
            self.controller.login_success(user)
        else:
            messagebox.showerror("Error", "Invalid credentials")
