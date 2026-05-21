import os
import customtkinter as ctk
from database.db_manager import DBManager
from backend.student import Student
from gui.sidebar import SidebarFrame
from gui.student_tab import StudentTab
from gui.grouping_tab import GroupingTab
from gui.stats_tab import StatsTab

# Modern theme setup
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue") 

class StudentGroupingApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Grupselc - Sistem Pembagian Kelompok")
        self.geometry("1280x850")
        self.minsize(1100, 750)
        
        # Configure global window background to dark slate
        self.configure(fg_color=("#F8FAFC", "#0B1120"))

        self.db = DBManager()
        self.students = []
        self.groups = []
        self.load_students_from_db()

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0) 
        self.grid_columnconfigure(1, weight=1)

        # Content container with soft padding
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.tabs = {
            "students": StudentTab(self.container, self),
            "grouping": GroupingTab(self.container, self),
            "stats": StatsTab(self.container, self)
        }

        self.sidebar = SidebarFrame(self, self.on_navigation_change)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        for tab_name, tab_frame in self.tabs.items():
            tab_frame.grid(row=0, column=0, sticky="nsew")

        self.show_tab("students")

    def load_students_from_db(self):
        db_records = self.db.get_all_students()
        self.students = [Student.from_dict(rec) for rec in db_records]

    def refresh_data(self):
        self.load_students_from_db()
        self.tabs["students"].refresh_student_list()
        self.tabs["stats"].refresh_statistics()
        self.tabs["grouping"].refresh_on_data_change()

    def show_tab(self, tab_name):
        for name, tab_frame in self.tabs.items():
            if name == tab_name:
                tab_frame.grid(row=0, column=0, sticky="nsew")
                if hasattr(tab_frame, "on_show"):
                    tab_frame.on_show()
            else:
                tab_frame.grid_forget()

    def on_navigation_change(self, tab_name):
        self.show_tab(tab_name)

    def show_notification(self, title, message, is_success=True):
        notif = ctk.CTkToplevel(self)
        notif.title("")
        notif.geometry("400x200")
        notif.resizable(False, False)
        
        # Modern shadow-like colors
        notif.configure(fg_color=("#FFFFFF", "#1E293B"))
        
        x = self.winfo_x() + (self.winfo_width() // 2) - 200
        y = self.winfo_y() + (self.winfo_height() // 2) - 100
        notif.geometry(f"+{x}+{y}")
        
        notif.transient(self)
        notif.after(200, notif.grab_set)
        
        bg_accent = "#10B981" if is_success else "#EF4444"

        accent_bar = ctk.CTkFrame(notif, height=6, fg_color=bg_accent, corner_radius=0)
        accent_bar.pack(fill="x", side="top")

        content = ctk.CTkFrame(notif, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=25, pady=20)

        # Title with Icon
        icon = "✅" if is_success else "⚠️"
        title_lbl = ctk.CTkLabel(
            content, 
            text=f"{icon}  {title}", 
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=bg_accent
        )
        title_lbl.pack(anchor="w", pady=(0, 8))

        msg_lbl = ctk.CTkLabel(
            content, 
            text=message, 
            font=ctk.CTkFont(size=13),
            text_color=("#334155", "#CBD5E1"),
            wraplength=350,
            justify="left"
        )
        msg_lbl.pack(anchor="w", fill="x", expand=True, pady=(0, 15))

        btn = ctk.CTkButton(
            content, 
            text="Mengerti", 
            width=100, 
            height=32, 
            corner_radius=8,
            command=notif.destroy,
            fg_color=bg_accent,
            hover_color="#059669" if is_success else "#DC2626",
            font=ctk.CTkFont(weight="bold")
        )
        btn.pack(anchor="e")
