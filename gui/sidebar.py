import customtkinter as ctk

class SidebarFrame(ctk.CTkFrame):
    def __init__(self, parent, nav_callback):
        # Menggunakan warna charcoal/navy tua yang modern
        super().__init__(parent, width=260, corner_radius=0, fg_color=("#F1F5F9", "#0F172A"))
        self.nav_callback = nav_callback

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=0)

        # Container logo
        self.logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.logo_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(35, 30))
        
        self.logo_label = ctk.CTkLabel(
            self.logo_frame,
            text="✨ Grupselc",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=("#2563EB", "#3B82F6")  # Accent blue glowing
        )
        self.logo_label.pack(side="left")

        # Nav Buttons Container
        self.nav_buttons_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.nav_buttons_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=10)
        self.nav_buttons_frame.grid_columnconfigure(0, weight=1)

        self.buttons = {}
        
        nav_items = [
            ("students", "👥   Daftar Mahasiswa"),
            ("grouping", "🧩   Bagi Kelompok"),
            ("stats", "📊   Statistik & Grafik")
        ]

        for i, (tab_name, label) in enumerate(nav_items):
            btn = ctk.CTkButton(
                self.nav_buttons_frame,
                text=label,
                anchor="w",
                font=ctk.CTkFont(size=14, weight="bold"),
                height=45,
                corner_radius=12,
                fg_color="transparent",
                text_color=("#475569", "#94A3B8"),
                hover_color=("#E2E8F0", "#1E293B"),
                command=lambda t=tab_name: self.select_nav(t)
            )
            btn.grid(row=i, column=0, sticky="ew", pady=6)
            self.buttons[tab_name] = btn

        # Theme Section
        self.theme_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.theme_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(10, 30))
        
        self.theme_label = ctk.CTkLabel(
            self.theme_frame, 
            text="TEMA TAMPILAN", 
            anchor="w",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("#64748B", "#64748B")
        )
        self.theme_label.pack(anchor="w", pady=(0, 5))

        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(
            self.theme_frame,
            values=["Dark", "Light", "System"],
            command=self.change_appearance_mode,
            fg_color=("#E2E8F0", "#1E293B"),
            button_color=("#CBD5E1", "#334155"),
            button_hover_color=("#94A3B8", "#475569"),
            text_color=("#0F172A", "#F8FAFC"),
            corner_radius=8,
            height=32
        )
        self.appearance_mode_optionemenu.pack(fill="x")

        self.active_tab = None
        self.select_nav("students")

    def select_nav(self, tab_name):
        if self.active_tab == tab_name:
            return

        # Reset previous
        if self.active_tab in self.buttons:
            self.buttons[self.active_tab].configure(
                fg_color="transparent",
                text_color=("#475569", "#94A3B8")
            )

        # Highlight new active button (Modern Blue Accent)
        self.buttons[tab_name].configure(
            fg_color=("#3B82F6", "#2563EB"), 
            text_color="#ffffff"
        )
        self.active_tab = tab_name
        self.nav_callback(tab_name)

    def change_appearance_mode(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)
