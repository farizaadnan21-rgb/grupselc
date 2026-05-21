import customtkinter as ctk
from tkinter import filedialog
from backend.group_generator import GroupGenerator

class GroupingTab(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app

        # Layout configuration: 2 columns (Settings: left, Results: right)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=3) # Left (Settings Pane) - width ~30%
        self.grid_columnconfigure(1, weight=7) # Right (Results Pane) - width ~70%

        # Create settings pane
        self.init_settings_pane()

        # Create results pane
        self.init_results_pane()

        # Initial render state
        self.refresh_on_data_change()

    def init_settings_pane(self):
        self.settings_frame = ctk.CTkFrame(self, fg_color=("gray95", "gray18"))
        self.settings_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        
        # Scrollable inner to prevent overflow on small screens
        scroll_inner = ctk.CTkScrollableFrame(self.settings_frame, fg_color="transparent")
        scroll_inner.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Title
        title_lbl = ctk.CTkLabel(
            scroll_inner, 
            text="Pengaturan Kelompok", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_lbl.pack(anchor="w", pady=(10, 20))

        # 1. Choose Algorithm Method
        method_lbl = ctk.CTkLabel(
            scroll_inner, 
            text="Metode Pembagian:", 
            font=ctk.CTkFont(size=13, weight="bold")
        )
        method_lbl.pack(anchor="w", pady=(5, 2))

        self.method_var = ctk.StringVar(value="balanced")
        self.method_menu = ctk.CTkOptionMenu(
            scroll_inner,
            values=[
                "Seimbang (Rata-rata Nilai)", 
                "Nilai Tertinggi (Rangking)", 
                "Acak (Random)"
            ],
            command=self.on_method_change
        )
        self.method_menu.pack(fill="x", pady=(0, 15))

        # Explanation Card based on Selected Method
        self.info_card = ctk.CTkFrame(scroll_inner, fg_color=("gray90", "gray15"), border_width=1, border_color="gray30")
        self.info_card.pack(fill="x", pady=(0, 20))
        self.info_lbl = ctk.CTkLabel(
            self.info_card,
            text="",
            font=ctk.CTkFont(size=11, slant="italic"),
            wraplength=220,
            justify="left"
        )
        self.info_lbl.pack(padx=10, pady=8)
        self.update_method_info()

        # 2. Constraint Selector (Group count OR member count)
        constraint_lbl = ctk.CTkLabel(
            scroll_inner, 
            text="Berdasarkan Parameter:", 
            font=ctk.CTkFont(size=13, weight="bold")
        )
        constraint_lbl.pack(anchor="w", pady=(5, 2))

        self.constraint_var = ctk.StringVar(value="num_groups")
        
        self.rb_groups = ctk.CTkRadioButton(
            scroll_inner, 
            text="Jumlah Kelompok", 
            variable=self.constraint_var, 
            value="num_groups",
            command=self.toggle_constraint_fields
        )
        self.rb_groups.pack(anchor="w", pady=5)

        self.rb_members = ctk.CTkRadioButton(
            scroll_inner, 
            text="Jumlah Anggota per Kelompok", 
            variable=self.constraint_var, 
            value="members_per_group",
            command=self.toggle_constraint_fields
        )
        self.rb_members.pack(anchor="w", pady=5)

        # 3. Input fields
        self.input_frame = ctk.CTkFrame(scroll_inner, fg_color="transparent")
        self.input_frame.pack(fill="x", pady=(10, 25))

        # Input Jumlah Kelompok
        self.groups_lbl = ctk.CTkLabel(self.input_frame, text="Jumlah Kelompok:", font=ctk.CTkFont(size=12, weight="bold"))
        self.groups_lbl.pack(anchor="w")
        self.groups_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Contoh: 4")
        self.groups_entry.pack(fill="x", pady=(0, 10))

        # Input Jumlah Anggota
        self.members_lbl = ctk.CTkLabel(self.input_frame, text="Anggota per Kelompok:", font=ctk.CTkFont(size=12, weight="bold"))
        self.members_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Contoh: 5")

        # 4. Generate Button
        self.btn_generate = ctk.CTkButton(
            scroll_inner,
            text="🚀 Bagi Kelompok",
            command=self.generate_groups,
            fg_color="#1f6aa5",
            hover_color="#155d27",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40
        )
        self.btn_generate.pack(fill="x", pady=5)

        # 5. Clear Button
        self.btn_clear = ctk.CTkButton(
            scroll_inner,
            text="Clear Hasil",
            command=self.clear_groups,
            fg_color="transparent",
            border_width=1,
            hover_color="gray30",
            font=ctk.CTkFont(size=12)
        )
        self.btn_clear.pack(fill="x", pady=5)

        # Initialize input fields visibility
        self.toggle_constraint_fields()

    def init_results_pane(self):
        self.results_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.results_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=0)
        self.results_frame.grid_rowconfigure(0, weight=0) # Header Toolbar
        self.results_frame.grid_rowconfigure(1, weight=1) # Scrollable Cards
        self.results_frame.grid_columnconfigure(0, weight=1)

        # Header / Tool section for results
        self.results_header = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        self.results_header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.results_header.grid_columnconfigure(0, weight=1)

        self.results_title = ctk.CTkLabel(
            self.results_header, 
            text="Hasil Pembagian Kelompok", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.results_title.grid(row=0, column=0, sticky="w")

        # Export Button (visible when groups generated)
        self.btn_export = ctk.CTkButton(
            self.results_header,
            text="💾 Ekspor Hasil (CSV)",
            command=self.export_results,
            fg_color="#2b2b2b",
            border_width=1,
            border_color="gray50",
            hover_color="gray30",
            width=150,
            state="disabled" # Disabled until groups exist
        )
        self.btn_export.grid(row=0, column=1, sticky="e")

        # Scrollable container for cards
        self.cards_scroll = ctk.CTkScrollableFrame(self.results_frame)
        self.cards_scroll.grid(row=1, column=0, sticky="nsew")
        self.cards_scroll.grid_columnconfigure(0, weight=1)
        self.cards_scroll.grid_columnconfigure(1, weight=1) # 2 columns of cards!

    def on_method_change(self, value):
        """Map human readable combo selection to backend variables."""
        if "Seimbang" in value:
            self.method_var.set("balanced")
        elif "Tertinggi" in value:
            self.method_var.set("highest_grade")
        else:
            self.method_var.set("random")
        self.update_method_info()

    def update_method_info(self):
        method = self.method_var.get()
        if method == "balanced":
            desc = "💡 Seimbang: Membagi mahasiswa ke dalam kelompok dengan mendistribusikan nilai secara merata (menggunakan metode serpentine). Rata-rata nilai antar kelompok akan cenderung setara/homogen."
        elif method == "highest_grade":
            desc = "💡 Nilai Tertinggi: Mengurutkan mahasiswa dari nilai tertinggi ke terendah, lalu membagi berurutan. Kelompok awal akan berisi mahasiswa dengan nilai-nilai tertinggi."
        else:
            desc = "💡 Acak: Membagi mahasiswa secara acak sepenuhnya tanpa mempertimbangkan faktor nilai."
        self.info_lbl.configure(text=desc)

    def toggle_constraint_fields(self):
        """Switch input text field enables based on the constraint choice."""
        mode = self.constraint_var.get()
        if mode == "num_groups":
            self.members_lbl.pack_forget()
            self.members_entry.pack_forget()
            
            self.groups_lbl.pack(anchor="w")
            self.groups_entry.pack(fill="x", pady=(0, 10))
            self.groups_entry.focus()
        else:
            self.groups_lbl.pack_forget()
            self.groups_entry.pack_forget()
            
            self.members_lbl.pack(anchor="w")
            self.members_entry.pack(fill="x", pady=(0, 10))
            self.members_entry.focus()

    def refresh_on_data_change(self):
        """Called when database adds/edits/deletes occur."""
        # Check if currently generated groups are still valid.
        # If students list has changed, we might want to clear groups or keep them but warn.
        # For simplicity, we just keep current groups in memory but if they are empty, we display placeholder.
        self.render_groups()

    def clear_groups(self):
        """Reset grouping results."""
        self.app.groups = []
        self.btn_export.configure(state="disabled")
        self.render_groups()

    def generate_groups(self):
        """Invoke backend GroupGenerator with inputs validation."""
        students = self.app.students
        if not students:
            self.app.show_notification("Gagal", "Tidak ada data mahasiswa di database. Tambahkan data terlebih dahulu.", is_success=False)
            return

        method = self.method_var.get()
        constraint = self.constraint_var.get()

        num_groups = None
        members_per_group = None

        if constraint == "num_groups":
            val_str = self.groups_entry.get().strip()
            if not val_str:
                self.app.show_notification("Input Tidak Valid", "Masukkan jumlah kelompok.", is_success=False)
                return
            try:
                num_groups = int(val_str)
                if num_groups <= 0:
                    raise ValueError()
            except ValueError:
                self.app.show_notification("Input Tidak Valid", "Jumlah kelompok harus berupa angka bulat positif.", is_success=False)
                return
            if num_groups > len(students):
                self.app.show_notification("Peringatan", f"Jumlah kelompok ({num_groups}) melebihi jumlah mahasiswa ({len(students)}). Jumlah kelompok disesuaikan.", is_success=True)
        else:
            val_str = self.members_entry.get().strip()
            if not val_str:
                self.app.show_notification("Input Tidak Valid", "Masukkan jumlah anggota per kelompok.", is_success=False)
                return
            try:
                members_per_group = int(val_str)
                if members_per_group <= 0:
                    raise ValueError()
            except ValueError:
                self.app.show_notification("Input Tidak Valid", "Jumlah anggota harus berupa angka bulat positif.", is_success=False)
                return
            if members_per_group > len(students):
                self.app.show_notification("Peringatan", f"Jumlah anggota ({members_per_group}) melebihi jumlah mahasiswa ({len(students)}).", is_success=True)

        # Call logic
        try:
            self.app.groups = GroupGenerator.generate_groups(
                students=students,
                method=method,
                num_groups=num_groups,
                members_per_group=members_per_group
            )
            
            if self.app.groups:
                self.btn_export.configure(state="normal")
                self.app.show_notification("Sukses", f"Berhasil membagi {len(students)} mahasiswa ke dalam {len(self.app.groups)} kelompok.", is_success=True)
            
            self.render_groups()
        except Exception as e:
            self.app.show_notification("Gagal Generate", f"Gagal membagi kelompok: {str(e)}", is_success=False)

    def render_groups(self):
        """Draw generated group cards."""
        # Clean current cards
        for widget in self.cards_scroll.winfo_children():
            widget.destroy()

        groups = self.app.groups

        if not groups:
            # Reconfigure grid to occupy full column for placeholder
            placeholder = ctk.CTkLabel(
                self.cards_scroll,
                text="Belum ada pembagian kelompok.\nSilakan atur parameter di panel sebelah kiri lalu klik 'Bagi Kelompok'.",
                text_color="gray50",
                font=ctk.CTkFont(size=14, slant="italic")
            )
            placeholder.grid(row=0, column=0, columnspan=2, pady=100, sticky="ew")
            return

        # Render each group as a Card Frame in a 2-column grid
        for idx, g in enumerate(groups):
            row = idx // 2
            col = idx % 2

            card = ctk.CTkFrame(
                self.cards_scroll, 
                fg_color=("gray95", "gray16"),
                border_width=1,
                border_color=("gray85", "gray25"),
                corner_radius=8
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

            # Grid padding for inside of cards
            card_title_frame = ctk.CTkFrame(card, fg_color=("#1f6aa5", "#1a5a8c"), corner_radius=0, height=35)
            card_title_frame.pack(fill="x", side="top")

            # Title text
            lbl_title = ctk.CTkLabel(
                card_title_frame, 
                text=g["group_name"], 
                text_color="#ffffff",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            lbl_title.pack(side="left", padx=12, pady=5)

            # Members count badge
            lbl_count = ctk.CTkLabel(
                card_title_frame,
                text=f"{len(g['members'])} Mhs",
                text_color="#ffffff",
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=("gray30", "gray20"),
                corner_radius=6,
                padx=6,
                pady=1
            )
            lbl_count.pack(side="right", padx=10)

            # Details body frame
            body = ctk.CTkFrame(card, fg_color="transparent")
            body.pack(fill="both", expand=True, padx=12, pady=10)

            # Stats text line
            stats_text = f"📊 Rerata: {g['average_grade']:.2f}  |  Min: {g['min_grade']:.1f}  |  Maks: {g['max_grade']:.1f}"
            lbl_stats = ctk.CTkLabel(
                body, 
                text=stats_text, 
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="gray50",
                anchor="w"
            )
            lbl_stats.pack(fill="x", pady=(0, 8))

            # Separator line
            sep = ctk.CTkFrame(body, height=1, fg_color=("gray85", "gray25"))
            sep.pack(fill="x", pady=(0, 8))

            # Members list inside text frame
            members_container = ctk.CTkFrame(body, fg_color="transparent")
            members_container.pack(fill="both", expand=True)

            for m_idx, m in enumerate(g["members"]):
                m_frame = ctk.CTkFrame(members_container, fg_color="transparent", height=24)
                m_frame.pack(fill="x", pady=1)
                m_frame.pack_propagate(False)

                # Bullet index
                lbl_no = ctk.CTkLabel(m_frame, text=f"{m_idx + 1}.", font=ctk.CTkFont(size=12), text_color="gray50", width=18, anchor="w")
                lbl_no.pack(side="left")

                # Student name & optional nim
                student_display_text = m.nama
                if m.nim:
                    student_display_text += f" ({m.nim})"
                
                lbl_mname = ctk.CTkLabel(m_frame, text=student_display_text, font=ctk.CTkFont(size=12), anchor="w")
                lbl_mname.pack(side="left", fill="x", expand=True)

                # Student grade
                lbl_mgrade = ctk.CTkLabel(m_frame, text=f"{m.nilai:.1f}", font=ctk.CTkFont(size=12, weight="bold"), text_color=("#1f6aa5", "#4ca6e8"), width=35, anchor="e")
                lbl_mgrade.pack(side="right")

    def export_results(self):
        """Export generated grouping result cards into a CSV layout."""
        if not self.app.groups:
            return

        file_path = filedialog.asksaveasfilename(
            title="Simpan Hasil Pembagian Kelompok",
            defaultextension=".csv",
            filetypes=[("CSV File (Comma Separated)", "*.csv")],
            initialfile="hasil_pembagian_kelompok.csv"
        )

        if not file_path:
            return

        try:
            import csv
            with open(file_path, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write header
                writer.writerow(["Kelompok", "Nama Mahasiswa", "NIM", "Nilai", "Kelas", "Rata-rata Nilai Kelompok"])
                
                for g in self.app.groups:
                    group_name = g["group_name"]
                    avg_grade = g["average_grade"]
                    
                    for idx, m in enumerate(g["members"]):
                        # Only show average on first row of the group to make it clean, or write it every row
                        writer.writerow([
                            group_name, 
                            m.nama, 
                            m.nim, 
                            m.nilai, 
                            m.kelas, 
                            avg_grade if idx == 0 else ""
                        ])
            
            self.app.show_notification("Sukses Ekspor", f"Hasil pembagian kelompok berhasil disimpan ke:\n{os.path.basename(file_path)}", is_success=True)
        except Exception as e:
            self.app.show_notification("Gagal Ekspor", f"Gagal mengekspor file: {str(e)}", is_success=False)
