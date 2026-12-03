import tkinter as tk
from tkinter import ttk, messagebox
import math
import requests
from io import BytesIO
from PIL import Image, ImageTk  

IMAGE_URLS = {
    "signup":     "https://i.pinimg.com/736x/a6/5f/17/a65f17406b896d4066d8a5411b7c3959.jpg",
    "home":       "https://i.pinimg.com/originals/34/bb/d6/34bbd625bdbed2b1c82186a0fd4ce5f9.png?nii=t",
    "membership": "https://i.pinimg.com/736x/67/90/ef/6790efd57f84c7b84d68a063e54d680a.jpg",
    "package":    "https://i.pinimg.com/736x/1f/86/2e/1f862e8cb523a27b8ce0b8aa92de50d6.jpg",
    "summary":    "https://i.pinimg.com/474x/c9/d4/85/c9d485b05cfb43612e273475468fdb0f.jpg?nii=t",  
    "default":    "https://i.pinimg.com/736x/7d/cf/9e/7dcf9e78b4d883ace0696d93c79a91a2.jpg"
}

# -----------------------------
# COLOR THEME
# -----------------------------
BG_DARK       = "#0F1217"
BG_CARD       = "#1A1F27"
ACCENT_RED    = "#C8102E"
ACCENT_GOLD   = "#FFD166"
TEXT_LIGHT    = "#EDEDED"
TEXT_GRAY     = "#A0A0A0"
BUTTON_DARK   = "#2A2F36"

# -----------------------------
# USER STORAGE (Simple)
# -----------------------------
USERS = {}

# -----------------------------
# PRICING CONFIG
# -----------------------------
MEMBERSHIP_RATES = {
    "daily":   {"student": 8,  "adult": 12, "senior": 6},
    "weekly":  {"student": 50, "adult": 70, "senior": 40},
    "monthly": {"student": 160,"adult": 220,"senior": 130},
}

TRAINER_RATE_PER_DAY    = 10
FACILITY_NIGHT_FEE      = 40
TRAINER_OVERNIGHT_RATE  = 30

PACKAGES = {
    "None":     None,
    "Yoga":     {"price": 60, "max_hours": 4,  "extra_rate": 8},
    "Zumba":    {"price": 70, "max_hours": 5,  "extra_rate": 10},
    "CrossFit": {"price": 90, "max_hours": 6,  "extra_rate": 15}
}

DAYS_IN_WEEK  = 7
DAYS_IN_MONTH = 30

# -----------------------------
# CLASSES 
# -----------------------------
class Membership:
    def __init__(self, plan, category, units, trainer):
        self.plan     = plan
        self.category = category
        self.units    = units
        self.trainer  = trainer

    def total_days(self):
        if self.plan == "daily":
            return self.units
        elif self.plan == "weekly":
            return self.units * DAYS_IN_WEEK
        return self.units * DAYS_IN_MONTH

    def calculate_cost(self):
        base    = MEMBERSHIP_RATES[self.plan][self.category] * self.units
        trainer = self.total_days() * TRAINER_RATE_PER_DAY if self.trainer else 0
        return base, trainer


class TrainingPackage:
    def __init__(self, name, hours, days, overnight=False):
        self.name       = name
        self.hours      = hours
        self.days       = days
        self.overnight  = overnight

    def calculate_cost(self):
        if self.name == "None":
            return 0, 0, 0

        pkg = PACKAGES[self.name]
        weeks = max(1, math.ceil(self.days / 7))

        base = pkg["price"] * weeks
        extra_hours = max(0, self.hours - pkg["max_hours"])
        extra_cost  = extra_hours * pkg["extra_rate"] * weeks

        overnight_fee = (TRAINER_OVERNIGHT_RATE + FACILITY_NIGHT_FEE) \
                        if self.overnight and self.days > 1 else 0

        return base, extra_cost, overnight_fee

# -----------------------------
# MAIN APP
# -----------------------------
class AyuboApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Ayubo Fitness")
        self.geometry("1100x700") 
        self.configure(bg=BG_DARK)

        self.data = {}
        self.images = {}

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", background=BG_DARK, foreground=TEXT_LIGHT, font=("Helvetica", 12))
        style.configure("TButton", font=("Helvetica", 13, "bold"))
        style.map("TButton", background=[("active", ACCENT_RED)], foreground=[("active", "white")])
        style.configure("Accent.TButton", background=ACCENT_RED, foreground="white")
        style.map("Accent.TButton", background=[("active", "#E63946")])

        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        self.frames = {}
        pages = (SignupPage, HomePage, MembershipPage, PackagePage, SummaryPage, MyMembershipsPage, GymInfoPage)
        for page in pages:
            frame = page(container, self)
            self.frames[page.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show("SignupPage")

    def show(self, page):
        self.frames[page].tkraise()

    def load_image(self, key):
        """downloads and caches images by key"""
        if key in self.images:
            return self.images[key]

        url = IMAGE_URLS.get(key, IMAGE_URLS["default"])
        try:
            response = requests.get(url, timeout=8)
            response.raise_for_status()
            img_data = BytesIO(response.content)
            pil_img = Image.open(img_data)
        
            pil_img = pil_img.resize((520, 620), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(pil_img)
            self.images[key] = photo
            return photo
        except Exception as e:
            print(f"wrong pictures {key}: {e}")
          
            fallback = tk.PhotoImage(width=520, height=620)
            fallback.put(("black",), to=(0,0,519,619))
            self.images[key] = fallback
            return fallback

# -----------------------------

# -----------------------------
class BasePage(ttk.Frame):
    def __init__(self, parent, app, title_text, image_key):
        super().__init__(parent)
        self.app = app
        self.image_key = image_key

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

     
        self.left = ttk.Frame(self, padding=40)
        self.left.grid(row=0, column=0, sticky="nsew")

        ttk.Label(self.left, text=title_text, font=("Helvetica", 28, "bold"),
                  foreground=ACCENT_GOLD).pack(pady=(0, 30))

    
        self.right = ttk.Frame(self)
        self.right.grid(row=0, column=1, sticky="nsew")

      
        self.photo_label = ttk.Label(self.right)
        self.photo_label.pack(fill="both", expand=True)

    def tkraise(self, *args, **kwargs):
       
        photo = self.app.load_image(self.image_key)
        self.photo_label.configure(image=photo)
        self.photo_label.image = photo  
        super().tkraise(*args, **kwargs)

# -----------------------------
# SIGNUP PAGE
# -----------------------------
class SignupPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "AYUBO FITNESS", "signup")

        form = ttk.Frame(self.left)
        form.pack(expand=True)

        ttk.Label(form, text="Create New Account", font=("Helvetica", 16)).pack(pady=20)

        ttk.Label(form, text="Username").pack(anchor="w")
        self.username = ttk.Entry(form, width=30, font=("Helvetica", 12))
        self.username.pack(pady=8, fill="x")

        ttk.Label(form, text="Password").pack(anchor="w", pady=(12,0))
        self.password = ttk.Entry(form, width=30, show="*", font=("Helvetica", 12))
        self.password.pack(pady=8, fill="x")

        ttk.Button(form, text="Sign Up", style="Accent.TButton", width=20,
                   command=self.signup).pack(pady=30)

    def signup(self):
        u = self.username.get().strip()
        p = self.password.get()

        if not u or not p:
            messagebox.showerror("Error", "Please fill in all fields")
            return

        if u in USERS:
            messagebox.showerror("Error", "Username already exists")
            return

        USERS[u] = p
        messagebox.showinfo("Success", "Account created successfully!")
        self.app.show("HomePage")

# -----------------------------
# HOME PAGE
# -----------------------------
class HomePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "WELCOME TO AYUBO", "home")

        btn_frame = ttk.Frame(self.left)
        btn_frame.pack(expand=True)

        ttk.Button(btn_frame, text="Calculate New Membership", style="Accent.TButton",
                   width=35, command=lambda: app.show("MembershipPage")).pack(pady=20, ipady=15)

        ttk.Button(btn_frame, text="My Memberships", width=35,
                   command=lambda: app.show("MyMembershipsPage")).pack(pady=12, ipady=15)

        ttk.Button(btn_frame, text="Gym Schedule & Info", width=35,
                   command=lambda: app.show("GymInfoPage")).pack(pady=12, ipady=15)

# -----------------------------
# MY MEMBERSHIPS PAGE
# -----------------------------
class MyMembershipsPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "MY MEMBERSHIPS", "default")

        ttk.Label(self.left, text="Your active memberships will appear here",
                  font=("Helvetica", 14), wraplength=500).pack(pady=40, expand=True)

        ttk.Button(self.left, text="← Back", width=15,
                   command=lambda: app.show("HomePage")).pack(pady=20)

# -----------------------------
# GYM INFO PAGE
# -----------------------------
class GymInfoPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "GYM SCHEDULE & INFO", "default")

        ttk.Label(self.left, text="Timetable, contacts, rules\n(Coming soon)",
                  font=("Helvetica", 14), wraplength=500).pack(pady=40, expand=True)

        ttk.Button(self.left, text="← Back", width=15,
                   command=lambda: app.show("HomePage")).pack(pady=20)

# -----------------------------
# MEMBERSHIP PAGE
# -----------------------------
class MembershipPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "MEMBERSHIP DETAILS", "membership")

        form = ttk.Frame(self.left)
        form.pack(expand=True, fill="x")

        ttk.Label(form, text="Membership Type:").pack(anchor="w")
        self.plan = tk.StringVar(value="daily")
        ttk.OptionMenu(form, self.plan, "daily", "daily", "weekly", "monthly").pack(fill="x", pady=6)

        ttk.Label(form, text="Customer Category:").pack(anchor="w", pady=(12,0))
        self.category = tk.StringVar(value="adult")
        ttk.OptionMenu(form, self.category, "adult", "student", "adult", "senior").pack(fill="x", pady=6)

        ttk.Label(form, text="Number of units:").pack(anchor="w", pady=(12,0))
        self.units = tk.StringVar(value="1")
        ttk.Entry(form, textvariable=self.units, width=10).pack(anchor="w", pady=6)

        self.trainer = tk.BooleanVar()
        ttk.Checkbutton(form, text="Add Personal Trainer (+10 AED/day)", variable=self.trainer).pack(anchor="w", pady=20)

        btn_frame = ttk.Frame(form)
        btn_frame.pack(pady=30, fill="x")

        ttk.Button(btn_frame, text="← Back", width=12,
                   command=lambda: app.show("HomePage")).pack(side="left")
        ttk.Button(btn_frame, text="Next →", style="Accent.TButton", width=12,
                   command=self.save).pack(side="right")

    def save(self):
        try:
            units = int(self.units.get())
            if units < 1:
                raise ValueError("Units must be at least 1")
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return

        self.app.data["membership"] = Membership(
            self.plan.get(), self.category.get(), units, self.trainer.get()
        )
        self.app.show("PackagePage")

# -----------------------------
# PACKAGE PAGE
# -----------------------------
class PackagePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "TRAINING PACKAGE", "package")

        form = ttk.Frame(self.left)
        form.pack(expand=True, fill="x")

        ttk.Label(form, text="Package:").pack(anchor="w")
        self.package = tk.StringVar(value="None")
        ttk.OptionMenu(form, self.package, "None", *PACKAGES.keys()).pack(fill="x", pady=6)

        ttk.Label(form, text="Hours per week:").pack(anchor="w", pady=(12,0))
        self.hours = tk.StringVar(value="0")
        ttk.Entry(form, textvariable=self.hours, width=10).pack(anchor="w", pady=6)

        self.overnight = tk.BooleanVar(value=False)
        ttk.Checkbutton(form, text="Add Overnight Bootcamp (trainer + facility fee)",
                        variable=self.overnight).pack(anchor="w", pady=20)

        btn_frame = ttk.Frame(form)
        btn_frame.pack(pady=30, fill="x")

        ttk.Button(btn_frame, text="← Back", width=12,
                   command=lambda: app.show("MembershipPage")).pack(side="left")
        ttk.Button(btn_frame, text="Show Summary →", style="Accent.TButton", width=15,
                   command=self.save).pack(side="right")

    def save(self):
        try:
            hrs = float(self.hours.get())
            if hrs < 0:
                raise ValueError("Hours cannot be negative")
            if hrs > 168:
                raise ValueError("Maximum 168 hours per week (24×7)")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        if self.package.get() == "None" and hrs > 0:
            messagebox.showerror("Invalid Selection", "Cannot enter hours without selecting a package")
            return

        mem = self.app.data["membership"]
        self.app.data["package"] = TrainingPackage(
            self.package.get(), hrs, mem.total_days(), self.overnight.get()
        )
        self.app.show("SummaryPage")

# -----------------------------
# SUMMARY PAGE
# -----------------------------
class SummaryPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "PAYMENT SUMMARY", "summary")

        self.text = tk.Text(self.left, width=60, height=22, font=("Courier", 11),
                            bg=BG_CARD, fg=TEXT_LIGHT, insertbackground="white",
                            relief="flat", borderwidth=0)
        self.text.pack(fill="both", expand=True, padx=10, pady=10)

        btn_frame = ttk.Frame(self.left)
        btn_frame.pack(pady=20, fill="x")

        ttk.Button(btn_frame, text="← Back to Package",
                   command=lambda: app.show("PackagePage")).pack(side="left")

        ttk.Button(btn_frame, text="New Calculation", style="Accent.TButton",
                   command=lambda: app.show("HomePage")).pack(side="right")

    def tkraise(self, *args, **kwargs):
        super().tkraise(*args, **kwargs)
        self.display()

    def display(self):
        mem = self.app.data.get("membership")
        pkg = self.app.data.get("package")

        if not mem or not pkg:
            text = "No data available"
        else:
            base, trainer = mem.calculate_cost()
            p_base, p_extra, overnight_fee = pkg.calculate_cost()
            total = round(base + trainer + p_base + p_extra + overnight_fee, 2)

            text = f"""AYUBO FITNESS INVOICE
═══════════════════════════════════════════════

Membership Type : {mem.plan.capitalize():<14}
Category        : {mem.category.capitalize():<14}
Total Days      : {mem.total_days():>5}

Base Membership  : AED {base:10,.2f}
Trainer Fee      : AED {trainer:10,.2f}

Package          : {pkg.name:<14}
Package Base     : AED {p_base:10,.2f}
Extra Hours      : AED {p_extra:10,.2f}
Overnight Fee    : AED {overnight_fee:10,.2f}
───────────────────────────────────────────────
TOTAL PAYABLE    : AED {total:10,.2f}

Thank you for choosing Ayubo Fitness!
"""

        self.text.config(state="normal")
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, text)
        self.text.config(state="disabled")

# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    AyuboApp().mainloop()