import customtkinter as ctk

class StatsTab(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app

        # Layout grid: 3 rows (Title, Cards, Chart)
        self.grid_rowconfigure(0, weight=0) # Title
        self.grid_rowconfigure(1, weight=0) # KPI Cards Frame
        self.grid_rowconfigure(2, weight=1) # Chart Canvas Frame
        self.grid_columnconfigure(0, weight=1)

        # Title
        self.title_lbl = ctk.CTkLabel(
            self, 
            text="Analisis & Statistik Nilai", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.title_lbl.grid(row=0, column=0, sticky="w", pady=(0, 15))

        # 1. KPI Cards Row
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        # 4 equal columns for KPIs
        for col in range(4):
            self.cards_frame.grid_columnconfigure(col, weight=1)

        self.kpi_widgets = {}
        self.create_kpi_cards()

        # 2. Chart Frame
        self.chart_frame = ctk.CTkFrame(self, fg_color=("gray95", "gray18"), corner_radius=8)
        self.chart_frame.grid(row=2, column=0, sticky="nsew")
        self.chart_frame.grid_rowconfigure(0, weight=0) # Chart Title
        self.chart_frame.grid_rowconfigure(1, weight=1) # Canvas
        self.chart_frame.grid_columnconfigure(0, weight=1)

        # Chart Header
        chart_title = ctk.CTkLabel(
            self.chart_frame, 
            text="Grafik Distribusi Rentang Nilai", 
            font=ctk.CTkFont(size=14, weight="bold")
        )
        chart_title.grid(row=0, column=0, sticky="w", padx=15, pady=10)

        # Canvas drawing container
        self.canvas = ctk.CTkCanvas(
            self.chart_frame, 
            highlightthickness=0, 
            bg="#2b2b2b" # Will be updated dynamically based on dark/light
        )
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        
        # Responsive binding
        self.canvas.bind("<Configure>", lambda e: self.draw_distribution_chart())

    def create_kpi_cards(self):
        kpis = [
            ("total", "Jumlah Mahasiswa", "👥", "#1f6aa5"),
            ("avg", "Rata-rata Nilai", "📊", "#28a745"),
            ("max", "Nilai Tertinggi", "🏆", "#fd7e14"),
            ("min", "Nilai Terendah", "📉", "#dc3545")
        ]

        for idx, (key, label, emoji, color) in enumerate(kpis):
            card = ctk.CTkFrame(
                self.cards_frame, 
                fg_color=("gray95", "gray16"),
                border_width=1,
                border_color=("gray85", "gray25"),
                corner_radius=8,
                height=90
            )
            card.grid(row=0, column=idx, padx=6, pady=0, sticky="ew")
            card.pack_propagate(False)

            # Left Accent Bar
            accent = ctk.CTkFrame(card, width=5, fg_color=color, corner_radius=0)
            accent.pack(side="left", fill="y")

            # Content container
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(side="left", fill="both", expand=True, padx=12, pady=10)

            # Title
            lbl_title = ctk.CTkLabel(inner, text=label, font=ctk.CTkFont(size=11, weight="bold"), text_color="gray50", anchor="w")
            lbl_title.pack(fill="x")

            # Value & Icon Layout
            val_frame = ctk.CTkFrame(inner, fg_color="transparent")
            val_frame.pack(fill="both", expand=True, pady=(2, 0))

            lbl_val = ctk.CTkLabel(val_frame, text="-", font=ctk.CTkFont(size=24, weight="bold"), anchor="w")
            lbl_val.pack(side="left")

            lbl_emoji = ctk.CTkLabel(val_frame, text=emoji, font=ctk.CTkFont(size=22), anchor="e")
            lbl_emoji.pack(side="right")

            self.kpi_widgets[key] = lbl_val

    def on_show(self):
        """Hook called when stats tab becomes visible."""
        self.refresh_statistics()

    def refresh_statistics(self):
        """Perform calculations on current students list and update GUI."""
        students = self.app.students

        if not students:
            # Empty values
            self.kpi_widgets["total"].configure(text="0")
            self.kpi_widgets["avg"].configure(text="-")
            self.kpi_widgets["max"].configure(text="-")
            self.kpi_widgets["min"].configure(text="-")
            self.draw_distribution_chart()
            return

        grades = [s.nilai for s in students]
        total_students = len(students)
        avg_grade = sum(grades) / total_students
        max_grade = max(grades)
        min_grade = min(grades)

        # Update KPI texts
        self.kpi_widgets["total"].configure(text=str(total_students))
        self.kpi_widgets["avg"].configure(text=f"{avg_grade:.2f}")
        self.kpi_widgets["max"].configure(text=f"{max_grade:.1f}")
        self.kpi_widgets["min"].configure(text=f"{min_grade:.1f}")

        # Redraw chart
        self.draw_distribution_chart()

    def get_chart_bg(self):
        """Get background color matching system theme."""
        # CustomTkinter base theme colors
        is_dark = ctk.get_appearance_mode() == "Dark"
        return "#1e1e1e" if is_dark else "#e5e5e5"

    def get_chart_fg(self):
        is_dark = ctk.get_appearance_mode() == "Dark"
        return "#ffffff" if is_dark else "#000000"

    def get_chart_grid(self):
        is_dark = ctk.get_appearance_mode() == "Dark"
        return "#333333" if is_dark else "#cccccc"

    def draw_distribution_chart(self):
        """Render custom bar chart inside the canvas based on student grades."""
        self.canvas.delete("all")

        # Set canvas background dynamically
        bg_color = self.get_chart_bg()
        fg_color = self.get_chart_fg()
        grid_color = self.get_chart_grid()
        self.canvas.configure(bg=bg_color)

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        # Handle initialization bounds
        if width <= 1 or height <= 1:
            return

        students = self.app.students

        if not students:
            # Display Empty State Text
            self.canvas.create_text(
                width // 2, 
                height // 2, 
                text="Tidak ada data mahasiswa. Tambahkan mahasiswa untuk melihat analisis statistik.",
                fill="gray50",
                font=("Arial", 12, "italic"),
                justify="center"
            )
            return

        # 1. Categorize grades into ranges
        # Ranges:
        # A: 90 - 100 (Excellent)
        # B: 80 - 89.9
        # C: 70 - 79.9
        # D: 60 - 69.9
        # E: 50 - 59.9
        # F: < 50 (Fail)
        buckets = {
            "< 50": 0,
            "50-59": 0,
            "60-69": 0,
            "70-79": 0,
            "80-89": 0,
            "90-100": 0
        }

        for s in students:
            val = s.nilai
            if val < 50:
                buckets["< 50"] += 1
            elif val < 60:
                buckets["50-59"] += 1
            elif val < 70:
                buckets["60-69"] += 1
            elif val < 80:
                buckets["70-79"] += 1
            elif val < 90:
                buckets["80-89"] += 1
            else:
                buckets["90-100"] += 1

        categories = list(buckets.keys())
        counts = list(buckets.values())
        max_count = max(counts) if counts else 0
        
        # Determine chart padding and boundaries
        pad_left = 50
        pad_right = 30
        pad_top = 40
        pad_bottom = 40

        graph_w = width - pad_left - pad_right
        graph_h = height - pad_top - pad_bottom

        # Draw grid lines & Y labels
        # We draw 4 horizontal grid levels
        grid_lines = 4
        y_max_scale = max(4, max_count + (4 - max_count % 4) if max_count % 4 != 0 else max_count)
        
        for g_idx in range(grid_lines + 1):
            val_y = (y_max_scale / grid_lines) * g_idx
            y_pos = pad_top + graph_h - (g_idx / grid_lines) * graph_h
            
            # Grid line (except the baseline)
            if g_idx > 0:
                self.canvas.create_line(pad_left, y_pos, width - pad_right, y_pos, fill=grid_color, dash=(2, 2))
            
            # Y label
            self.canvas.create_text(pad_left - 15, y_pos, text=f"{int(val_y)}", fill="gray50", font=("Arial", 10, "bold"), anchor="e")

        # Draw baseline
        self.canvas.create_line(pad_left, pad_top + graph_h, width - pad_right, pad_top + graph_h, fill=fg_color, width=2)

        # Draw Bars
        num_categories = len(categories)
        bar_gap = 15
        total_gaps_w = bar_gap * (num_categories + 1)
        bar_w = (graph_w - total_gaps_w) / num_categories

        for b_idx, (cat, count) in enumerate(zip(categories, counts)):
            x_left = pad_left + bar_gap + b_idx * (bar_w + bar_gap)
            x_right = x_left + bar_w
            
            # Calculate height proportional to scale
            norm_val = count / y_max_scale
            bar_height = norm_val * graph_h
            y_top = pad_top + graph_h - bar_height
            y_bottom = pad_top + graph_h

            # Accent color: blue gradient depending on heights
            # Let's make bars look sleek with rounder tops (simulated or simple rectangle with top border)
            color_accent = "#1f6aa5" # standard ctblue
            if count > 0:
                self.canvas.create_rectangle(
                    x_left, y_top, x_right, y_bottom, 
                    fill=color_accent, 
                    outline=color_accent,
                    width=1
                )
                # Value label on top of the bar
                self.canvas.create_text(
                    x_left + bar_w / 2, 
                    y_top - 12, 
                    text=str(count), 
                    fill=fg_color, 
                    font=("Arial", 11, "bold")
                )

            # X axis label
            self.canvas.create_text(
                x_left + bar_w / 2, 
                pad_top + graph_h + 18, 
                text=cat, 
                fill="gray50", 
                font=("Arial", 10, "bold")
            )
            
        # Draw Y title
        self.canvas.create_text(
            15, pad_top + graph_h / 2, 
            text="J u m l a h   M a h a s i s w a", 
            fill="gray50", 
            font=("Arial", 9, "bold"), 
            angle=90
        )
