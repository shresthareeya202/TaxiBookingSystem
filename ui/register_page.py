import tkinter as tk
from tkinter import messagebox
from ui.main_window import BG_COLOR, ACCENT_COLOR, TEXT_COLOR, INPUT_BG, BUTTON_BG, BUTTON_FG

class RegisterPage(tk.Frame):
    def __init__(self, controller, role="customer"):
        super().__init__(controller)
        self.controller = controller
        self.role = role
        
        # Background
        if controller.bg_image:
             bg_label = tk.Label(self, image=controller.bg_image)
             bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Center Card Frame
        card = tk.Frame(self, bg=BG_COLOR, padx=30, pady=30, relief="flat")
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text=f"REGISTER AS {role.upper()}", font=("Helvetica", 20, "bold"), bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=(0, 20))
        
        self.entries = {}
        fields = ["Name", "Email", "Password", "Address", "Phone"]
        
        for field in fields:
            tk.Label(card, text=field.upper(), bg=BG_COLOR, fg=TEXT_COLOR, font=("Helvetica", 9, "bold")).pack(anchor="w")
            entry = tk.Entry(card, bg=INPUT_BG, fg=TEXT_COLOR, insertbackground="white", font=("Helvetica", 11), relief="flat", bd=5)
            if field == "Password":
                entry.config(show="*")
            entry.pack(fill="x", pady=(0, 10))
            self.entries[field] = entry
            
        tk.Button(card, text="REGISTER", command=self.register, bg=BUTTON_BG, fg=BUTTON_FG, font=("Helvetica", 11, "bold"), relief="flat", cursor="hand2").pack(pady=20, fill="x")
        tk.Button(card, text="Back to Login", command=controller.show_login, bg=BG_COLOR, fg=TEXT_COLOR, font=("Helvetica", 10), relief="flat", bd=0, cursor="hand2").pack()

    def register(self):
        data = {field: entry.get() for field, entry in self.entries.items()}
        
        if not all(data.values()):
            messagebox.showwarning("Warning", "All fields are required")
            return
            
        success = self.controller.db.add_user(
            data["Name"], 
            data["Email"], 
            data["Password"], 
            self.role, 
            data["Address"], 
            data["Phone"]
        )
        
        if success:
            messagebox.showinfo("Success", "Registration successful! Please login.")
            self.controller.show_login()
        else:
            messagebox.showerror("Error", "Email already exists")
