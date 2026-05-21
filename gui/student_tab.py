import os
import customtkinter as ctk
from tkinter import filedialog
from utils.validation import Validation
from utils.file_handler import FileHandler
from backend.student import Student

class StudentFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, on_save, student=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("450x500")
        self.resizable(False, False)
        self.transient(parent)
        self.after(200, self.grab_set)

        self.on_save = on_save
        self.student = student

        # Center window
        x = parent.winfo_x() + (parent.winfo_width() // 2) - 225
        y = parent.winfo_y() + (parent.winfo_height() // 2) - 250
        self.geometry(f"+{x}+{y}")

        # Title Label
        self.title_lbl = ctk.CTkLabel(
            self, 
            text=title, 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.title_lbl.pack(pady=(20, 10))

        # Mode Selector (Only for adding new student, edit mode stays as is or shows complete)
        self.mode_var = ctk.StringVar(value="Lengkap" if (student and (student.nim or student.kelas)) else "Sederhana")
        
        self.mode_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.mode_frame.pack(fill="x", padx=30, pady=(0, 15))
        
        self.mode_lbl = ctk.CTkLabel(self.mode_frame, text="Mode Input:", font=ctk.CTkFont(size=12, weight="bold"))
        self.mode_lbl.pack(anchor="w", pady=(0, 2))
        
        self.mode_select = ctk.CTkSegmentedButton(
            self.mode_frame,
            values=["Sederhana", "Lengkap"],
            command=self.toggle_mode,
            variable=self.mode_var
        )
        self.mode_select.pack(fill="x")

        # Form fields container
        self.form_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.form_frame.pack(fill="both", expand=True, padx=30)

        # Fields
        # 1. Nama
        self.nama_lbl = ctk.CTkLabel(self.form_frame, text="Nama Lengkap *", font=ctk.CTkFont(size=12, weight="bold"))
        self.nama_lbl.pack(anchor="w", pady=(5, 2))
        self.nama_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Contoh: Budi Santoso")
        self.nama_entry.pack(fill="x", pady=(0, 10))

        # 2. Nilai
        self.nilai_lbl = ctk.CTkLabel(self.form_frame, text="Nilai (0 - 100) *", font=ctk.CTkFont(size=12, weight="bold"))
        self.nilai_lbl.pack(anchor="w", pady=(5, 2))
        self.nilai_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Contoh: 85.5")
        self.nilai_entry.pack(fill="x", pady=(0, 10))

        # 3. NIM (Optional, in complete mode)
        self.nim_lbl = ctk.CTkLabel(self.form_frame, text="NIM (Nomor Induk Mahasiswa)", font=ctk.CTkFont(size=12, weight="bold"))
        self.nim_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Contoh: 2201010045")
        
        # 4. Kelas (Optional, in complete mode)
        self.kelas_lbl = ctk.CTkLabel(self.form_frame, text="Kelas", font=ctk.CTkFont(size=12, weight="bold"))
        self.kelas_entry = ctk.CTkEntry(self.form_frame, placeholder_text="Contoh: TI-4A")

        # Error label for validation warnings
        self.error_lbl = ctk.CTkLabel(
            self, 
            text="", 
            text_color="#dc3545", 
            font=ctk.CTkFont(size=12, weight="bold"),
            wraplength=380
        )
        self.error_lbl.pack(pady=5)

        # Button actions
        self.actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.actions_frame.pack(fill="x", side="bottom", padx=30, pady=20)
        
        self.btn_cancel = ctk.CTkButton(
            self.actions_frame, 
            text="Batal", 
            fg_color="transparent", 
            border_width=1, 
            text_color=("gray10", "gray90"),
            command=self.destroy,
            width=100
        )
        self.btn_cancel.pack(side="left")

        self.btn_save = ctk.CTkButton(
            self.actions_frame, 
            text="Simpan", 
            fg_color="#1f6aa5",
            hover_color="#155d27",
            command=self.save,
            width=100
        )
        self.btn_save.pack(side="right")

        # Populate if editing
        if self.student:
            self.nama_entry.insert(0, self.student.nama)
            self.nilai_entry.insert(0, str(self.student.nilai))
            if self.student.nim:
                self.nim_entry.insert(0, self.student.nim)
            if self.student.kelas:
                self.kelas_entry.insert(0, self.student.kelas)

        # Apply initial mode display
        self.toggle_mode(self.mode_var.get())

    def toggle_mode(self, mode):
        """Show or hide optional fields based on manual input mode."""
        if mode == "Sederhana":
            self.nim_lbl.pack_forget()
            self.nim_entry.pack_forget()
            self.kelas_lbl.pack_forget()
            self.kelas_entry.pack_forget()
        else: # Lengkap
            # Insert after the Nilai entry field
            self.nim_lbl.pack(anchor="w", pady=(5, 2))
            self.nim_entry.pack(fill="x", pady=(0, 10))
            self.kelas_lbl.pack(anchor="w", pady=(5, 2))
            self.kelas_entry.pack(fill="x", pady=(0, 10))

    def save(self):
        """Validate input and invoke on_save callback."""
        nama = self.nama_entry.get().strip()
        nilai = self.nilai_entry.get().strip()
        
        # Determine values depending on mode
        is_lengkap = (self.mode_var.get() == "Lengkap")
        nim = self.nim_entry.get().strip() if is_lengkap else ""
        kelas = self.kelas_entry.get().strip() if is_lengkap else ""

        # Validations
        ok, res_nama = Validation.validate_name(nama)
        if not ok:
            self.error_lbl.configure(text=f"Error: {res_nama}")
            return
        
        ok, res_nilai = Validation.validate_grade(nilai)
        if not ok:
            self.error_lbl.configure(text=f"Error: {res_nilai}")
            return

        res_nim = ""
        if is_lengkap and nim:
            ok, res_nim_val = Validation.validate_nim(nim)
            if not ok:
                self.error_lbl.configure(text=f"Error NIM: {res_nim_val}")
                return
            res_nim = res_nim_val

        res_kelas = ""
        if is_lengkap and kelas:
            ok, res_kelas_val = Validation.validate_class(kelas)
            if not ok:
                self.error_lbl.configure(text=f"Error Kelas: {res_kelas_val}")
                return
            res_kelas = res_kelas_val

        # Create or update student dict data
        student_data = {
            "nama": res_nama,
            "nilai": res_nilai,
            "nim": res_nim,
            "kelas": res_kelas
        }

        if self.student:
            student_data["id"] = self.student.id

        self.on_save(student_data)
        self.destroy()


class StudentTab(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app

        # Layout grids
        self.grid_rowconfigure(0, weight=0) # Title & Toolbar
        self.grid_rowconfigure(1, weight=0) # Search & Filters
        self.grid_rowconfigure(2, weight=1) # Scrollable list table
        self.grid_columnconfigure(0, weight=1)

        # Title & Toolbar
        self.init_header()

        # Search & Filter controls
        self.init_filters()

        # Students list table container
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=2, column=0, sticky="nsew", pady=(10, 0))
        self.list_frame.grid_columnconfigure(0, weight=1)

        # Render list initially
        self.refresh_student_list()

    def on_show(self):
        """Hook when tab is shown."""
        # Refresh the class combobox dynamically on showing
        self.update_class_filter_options()

    def init_header(self):
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        self.header_frame.grid_columnconfigure(0, weight=1)

        # Header Title
        self.title_lbl = ctk.CTkLabel(
            self.header_frame, 
            text="Daftar Mahasiswa", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.title_lbl.grid(row=0, column=0, sticky="w")

        # Toolbar Actions Container
        self.toolbar = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.toolbar.grid(row=0, column=1, sticky="e")

        self.btn_add = ctk.CTkButton(
            self.toolbar,
            text="+ Tambah Manual",
            command=self.open_add_dialog,
            fg_color="#1f6aa5",
            hover_color="#155d27",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=35
        )
        self.btn_add.pack(side="left", padx=5)

        self.btn_import = ctk.CTkButton(
            self.toolbar,
            text="📥 Import Excel/CSV",
            command=self.import_file,
            fg_color="#2b2b2b",
            border_width=1,
            border_color="gray50",
            hover_color="gray30",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=35
        )
        self.btn_import.pack(side="left", padx=5)

        self.btn_reset = ctk.CTkButton(
            self.toolbar,
            text="⚠️ Reset Semua",
            command=self.confirm_reset,
            fg_color="#bd2130",
            hover_color="#8b1824",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=35
        )
        self.btn_reset.pack(side="left", padx=5)

    def init_filters(self):
        self.filter_frame = ctk.CTkFrame(self, fg_color=("gray95", "gray18"), height=75, corner_radius=8)
        self.filter_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.filter_frame.pack_propagate(False)

        # Internal container padding
        inner = ctk.CTkFrame(self.filter_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=12)

        # 1. Search name/nim
        self.search_entry = ctk.CTkEntry(inner, placeholder_text="Cari Nama atau NIM...", width=200)
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_students())

        # 2. Filter Grade Min
        self.min_grade_entry = ctk.CTkEntry(inner, placeholder_text="Nilai Min", width=80)
        self.min_grade_entry.pack(side="left", padx=5)
        self.min_grade_entry.bind("<KeyRelease>", lambda e: self.filter_students())

        # 3. Filter Grade Max
        self.max_grade_entry = ctk.CTkEntry(inner, placeholder_text="Nilai Maks", width=80)
        self.max_grade_entry.pack(side="left", padx=5)
        self.max_grade_entry.bind("<KeyRelease>", lambda e: self.filter_students())

        # 4. Filter Kelas
        self.class_filter_var = ctk.StringVar(value="Semua Kelas")
        self.class_filter_menu = ctk.CTkComboBox(
            inner, 
            values=["Semua Kelas"], 
            variable=self.class_filter_var, 
            command=lambda v: self.filter_students(),
            width=130
        )
        self.class_filter_menu.pack(side="left", padx=5)

        # 5. Clear Filter Button
        self.btn_clear_filter = ctk.CTkButton(
            inner,
            text="Clear",
            width=60,
            fg_color="transparent",
            border_width=1,
            hover_color="gray30",
            command=self.clear_all_filters
        )
        self.btn_clear_filter.pack(side="left", padx=10)

        # Total Info text
        self.total_info_lbl = ctk.CTkLabel(
            inner, 
            text="Total: 0", 
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.total_info_lbl.pack(side="right", padx=(5, 0))

    def update_class_filter_options(self):
        """Retrieve all unique classes from current students and populate filter options."""
        classes = set()
        for s in self.app.students:
            if s.kelas:
                classes.add(s.kelas)
        
        options = ["Semua Kelas"] + sorted(list(classes))
        self.class_filter_menu.configure(values=options)

    def clear_all_filters(self):
        self.search_entry.delete(0, 'end')
        self.min_grade_entry.delete(0, 'end')
        self.max_grade_entry.delete(0, 'end')
        self.class_filter_var.set("Semua Kelas")
        self.filter_students()

    def filter_students(self):
        """Apply keyword, grades, and class filters on the loaded students."""
        keyword = self.search_entry.get().lower().strip()
        class_sel = self.class_filter_var.get()
        
        # Min Grade parse
        min_g_str = self.min_grade_entry.get().strip()
        min_grade = None
        if min_g_str:
            try:
                min_grade = float(min_g_str.replace(",", "."))
            except ValueError:
                pass

        # Max Grade parse
        max_g_str = self.max_grade_entry.get().strip()
        max_grade = None
        if max_g_str:
            try:
                max_grade = float(max_g_str.replace(",", "."))
            except ValueError:
                pass

        filtered = []
        for s in self.app.students:
            # 1. Search Keyword (Name or NIM)
            if keyword and (keyword not in s.nama.lower() and keyword not in s.nim.lower()):
                continue
            
            # 2. Class filter
            if class_sel != "Semua Kelas" and s.kelas != class_sel:
                continue

            # 3. Min Grade
            if min_grade is not None and s.nilai < min_grade:
                continue

            # 4. Max Grade
            if max_grade is not None and s.nilai > max_grade:
                continue

            filtered.append(s)

        self.render_students(filtered)

    def refresh_student_list(self):
        """Reload all students from cache and render."""
        self.update_class_filter_options()
        self.filter_students()

    def render_students(self, student_list):
        """Draw student list into the scrollable frame."""
        # Clean current children
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        self.total_info_lbl.configure(text=f"Total: {len(student_list)} mhs")

        if not student_list:
            placeholder = ctk.CTkLabel(
                self.list_frame,
                text="Tidak ada data mahasiswa yang cocok atau database kosong.",
                text_color="gray50",
                font=ctk.CTkFont(size=14, slant="italic")
            )
            placeholder.pack(pady=40)
            return

        # Header Row inside scrollable frame (to scroll along with items if list is long)
        header_row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        header_row.pack(fill="x", padx=5, pady=(0, 8))
        
        # Grid column configure
        # Widths: NIM (0.2), Nama (0.4), Nilai (0.15), Kelas (0.15), Aksi (0.1)
        header_row.grid_columnconfigure(0, weight=2) # NIM
        header_row.grid_columnconfigure(1, weight=4) # Nama
        header_row.grid_columnconfigure(2, weight=1) # Nilai
        header_row.grid_columnconfigure(3, weight=1) # Kelas
        header_row.grid_columnconfigure(4, weight=2) # Aksi

        headers = [("NIM", 0), ("Nama Mahasiswa", 1), ("Nilai", 2), ("Kelas", 3), ("Aksi", 4)]
        for label_text, col in headers:
            anchor = "center" if col in [2, 3, 4] else "w"
            h_lbl = ctk.CTkLabel(
                header_row, 
                text=label_text, 
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor=anchor,
                text_color="gray50"
            )
            h_lbl.grid(row=0, column=col, sticky="nsew" if col==4 else "ew", padx=5)

        # Draw student records
        for i, s in enumerate(student_list):
            # Card frame for each student
            card = ctk.CTkFrame(
                self.list_frame, 
                fg_color=("gray95", "gray16") if i % 2 == 0 else ("gray90", "gray14"),
                border_width=1,
                border_color=("gray85", "gray20"),
                corner_radius=6,
                height=45
            )
            card.pack(fill="x", pady=3)
            card.pack_propagate(False)

            card.grid_columnconfigure(0, weight=2) # NIM
            card.grid_columnconfigure(1, weight=4) # Nama
            card.grid_columnconfigure(2, weight=1) # Nilai
            card.grid_columnconfigure(3, weight=1) # Kelas
            card.grid_columnconfigure(4, weight=2) # Aksi

            # 1. NIM
            lbl_nim = ctk.CTkLabel(card, text=s.nim if s.nim else "-", anchor="w", font=ctk.CTkFont(size=13))
            lbl_nim.grid(row=0, column=0, sticky="ew", padx=10, pady=8)

            # 2. Nama
            lbl_nama = ctk.CTkLabel(card, text=s.nama, anchor="w", font=ctk.CTkFont(size=13, weight="bold"))
            lbl_nama.grid(row=0, column=1, sticky="ew", padx=10, pady=8)

            # 3. Nilai
            lbl_nilai = ctk.CTkLabel(card, text=f"{s.nilai:.2f}", anchor="center", font=ctk.CTkFont(size=13))
            lbl_nilai.grid(row=0, column=2, sticky="ew", padx=10, pady=8)

            # 4. Kelas
            lbl_kelas = ctk.CTkLabel(card, text=s.kelas if s.kelas else "-", anchor="center", font=ctk.CTkFont(size=13))
            lbl_kelas.grid(row=0, column=3, sticky="ew", padx=10, pady=8)

            # 5. Aksi (Edit, Hapus)
            actions = ctk.CTkFrame(card, fg_color="transparent")
            actions.grid(row=0, column=4, sticky="ns", padx=5)

            btn_edit = ctk.CTkButton(
                actions, 
                text="✏️", 
                width=30, 
                height=26, 
                fg_color="transparent", 
                hover_color=("gray75", "gray25"), 
                text_color=("gray10", "white"),
                command=lambda student_obj=s: self.open_edit_dialog(student_obj)
            )
            btn_edit.pack(side="left", padx=2)

            btn_delete = ctk.CTkButton(
                actions, 
                text="🗑️", 
                width=30, 
                height=26, 
                fg_color="transparent", 
                hover_color=("#ffcccc", "#4d1010"), 
                text_color="#dc3545",
                command=lambda student_id=s.id, student_name=s.nama: self.confirm_delete(student_id, student_name)
            )
            btn_delete.pack(side="left", padx=2)

    # Operations
    def open_add_dialog(self):
        """Open add dialog window."""
        StudentFormDialog(self, "Tambah Data Mahasiswa", self.add_student_callback)

    def add_student_callback(self, data):
        """Add student in SQLite database."""
        try:
            self.app.db.add_student(
                nama=data["nama"],
                nilai=data["nilai"],
                nim=data["nim"],
                kelas=data["kelas"]
            )
            self.app.refresh_data()
            self.app.show_notification("Sukses", f"Berhasil menambahkan mahasiswa: {data['nama']}", is_success=True)
        except Exception as e:
            self.app.show_notification("Gagal", f"Gagal menambahkan data: {str(e)}", is_success=False)

    def open_edit_dialog(self, student_obj):
        """Open edit dialog window prefilled with details."""
        StudentFormDialog(self, f"Edit Data: {student_obj.nama}", self.edit_student_callback, student=student_obj)

    def edit_student_callback(self, data):
        """Update student record in SQLite."""
        try:
            self.app.db.update_student(
                student_id=data["id"],
                nama=data["nama"],
                nilai=data["nilai"],
                nim=data["nim"],
                kelas=data["kelas"]
            )
            self.app.refresh_data()
            self.app.show_notification("Sukses", f"Berhasil memperbarui data: {data['nama']}", is_success=True)
        except Exception as e:
            self.app.show_notification("Gagal", f"Gagal memperbarui data: {str(e)}", is_success=False)

    def confirm_delete(self, student_id, student_name):
        """Show confirmation dialog before deleting."""
        confirm_win = ctk.CTkToplevel(self)
        confirm_win.title("Konfirmasi Hapus")
        confirm_win.geometry("380x160")
        confirm_win.resizable(False, False)
        
        # Center relative to main screen
        x = self.app.winfo_x() + (self.app.winfo_width() // 2) - 190
        y = self.app.winfo_y() + (self.app.winfo_height() // 2) - 80
        confirm_win.geometry(f"+{x}+{y}")
        
        confirm_win.transient(self.app)
        confirm_win.after(200, confirm_win.grab_set)

        content = ctk.CTkFrame(confirm_win, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)

        lbl = ctk.CTkLabel(
            content, 
            text=f"Apakah Anda yakin ingin menghapus data mahasiswa:\n\n\"{student_name}\"?",
            wraplength=340,
            justify="center"
        )
        lbl.pack(pady=(0, 15))

        btns = ctk.CTkFrame(content, fg_color="transparent")
        btns.pack(fill="x")

        def proceed_delete():
            try:
                self.app.db.delete_student(student_id)
                self.app.refresh_data()
                confirm_win.destroy()
                self.app.show_notification("Sukses", f"Data \"{student_name}\" berhasil dihapus.", is_success=True)
            except Exception as e:
                confirm_win.destroy()
                self.app.show_notification("Gagal", f"Gagal menghapus data: {str(e)}", is_success=False)

        btn_cancel = ctk.CTkButton(
            btns, 
            text="Batal", 
            fg_color="transparent", 
            border_width=1,
            text_color=("gray10", "gray90"),
            command=confirm_win.destroy,
            width=90
        )
        btn_cancel.pack(side="left", padx=(40, 0))

        btn_yes = ctk.CTkButton(
            btns, 
            text="Hapus", 
            fg_color="#dc3545",
            hover_color="#bd2130",
            command=proceed_delete,
            width=90
        )
        btn_yes.pack(side="right", padx=(0, 40))

    def confirm_reset(self):
        """Show verification before database reset."""
        confirm_win = ctk.CTkToplevel(self)
        confirm_win.title("⚠️ Peringatan Reset")
        confirm_win.geometry("380x180")
        confirm_win.resizable(False, False)
        
        x = self.app.winfo_x() + (self.app.winfo_width() // 2) - 190
        y = self.app.winfo_y() + (self.app.winfo_height() // 2) - 90
        confirm_win.geometry(f"+{x}+{y}")
        
        confirm_win.transient(self.app)
        confirm_win.after(200, confirm_win.grab_set)

        content = ctk.CTkFrame(confirm_win, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)

        lbl = ctk.CTkLabel(
            content, 
            text="Apakah Anda yakin ingin MENGHAPUS SEMUA data mahasiswa di database?\n\nTindakan ini tidak dapat dibatalkan.",
            wraplength=340,
            justify="center",
            text_color="#dc3545"
        )
        lbl.pack(pady=(0, 15))

        btns = ctk.CTkFrame(content, fg_color="transparent")
        btns.pack(fill="x")

        def proceed_reset():
            try:
                self.app.db.reset_db()
                self.app.refresh_data()
                confirm_win.destroy()
                self.app.show_notification("Sukses", "Seluruh data mahasiswa berhasil direset.", is_success=True)
            except Exception as e:
                confirm_win.destroy()
                self.app.show_notification("Gagal", f"Gagal mereset data: {str(e)}", is_success=False)

        btn_cancel = ctk.CTkButton(
            btns, 
            text="Batal", 
            fg_color="transparent", 
            border_width=1,
            text_color=("gray10", "gray90"),
            command=confirm_win.destroy,
            width=90
        )
        btn_cancel.pack(side="left", padx=(40, 0))

        btn_yes = ctk.CTkButton(
            btns, 
            text="Reset", 
            fg_color="#dc3545",
            hover_color="#bd2130",
            command=proceed_reset,
            width=90
        )
        btn_yes.pack(side="right", padx=(0, 40))

    def import_file(self):
        """Open file dialog, call parser, insert valid rows in bulk, and report errors."""
        file_path = filedialog.askopenfilename(
            title="Pilih File Excel atau CSV",
            filetypes=[
                ("File Data", "*.csv *.xlsx"),
                ("Excel Spreadsheet", "*.xlsx"),
                ("CSV File (Comma Separated)", "*.csv")
            ]
        )

        if not file_path:
            return

        # Show a loading/progress info if needed, but file_handler is very fast
        res = FileHandler.import_file(file_path)

        if not res["success"]:
            # Check if there is specific error information
            err_details = "\n".join(res["errors"][:5])
            if len(res["errors"]) > 5:
                err_details += f"\n... dan {len(res['errors'])-5} error lainnya."
            
            self.app.show_notification(
                "Gagal Import", 
                f"{res['message']}\n\nDetail:\n{err_details}", 
                is_success=False
            )
            return

        # Insert data
        students_to_add = []
        for s in res["data"]:
            students_to_add.append((s["nama"], s["nilai"], s["nim"], s["kelas"]))

        try:
            self.app.db.add_students_bulk(students_to_add)
            self.app.refresh_data()
            
            # Construct success message
            success_msg = res["message"]
            if res["errors"]:
                # Show errors if some rows failed
                err_details = "\n".join(res["errors"][:5])
                if len(res["errors"]) > 5:
                    err_details += f"\n... dan {len(res['errors'])-5} error lainnya."
                
                # Show details popup
                self.show_import_summary_popup(success_msg, err_details)
            else:
                self.app.show_notification("Sukses Import", success_msg, is_success=True)
                
        except Exception as e:
            self.app.show_notification("Gagal Database", f"Gagal menyimpan data import ke database: {str(e)}", is_success=False)

    def show_import_summary_popup(self, summary_msg, error_logs):
        """Show summary log for import when there are skipped/invalid rows."""
        summary_win = ctk.CTkToplevel(self)
        summary_win.title("Ringkasan Hasil Import")
        summary_win.geometry("500x380")
        summary_win.resizable(False, False)
        
        x = self.app.winfo_x() + (self.app.winfo_width() // 2) - 250
        y = self.app.winfo_y() + (self.app.winfo_height() // 2) - 190
        summary_win.geometry(f"+{x}+{y}")
        
        summary_win.transient(self.app)
        summary_win.after(200, summary_win.grab_set)

        content = ctk.CTkFrame(summary_win, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)

        title_lbl = ctk.CTkLabel(
            content, 
            text="⚠️ Import Selesai dengan Beberapa Peringatan", 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ffc107"
        )
        title_lbl.pack(anchor="w", pady=(0, 5))

        msg_lbl = ctk.CTkLabel(
            content, 
            text=summary_msg + "\n\nBaris-baris berikut tidak diimpor karena tidak memenuhi kriteria validasi:",
            font=ctk.CTkFont(size=12),
            wraplength=460,
            justify="left"
        )
        msg_lbl.pack(anchor="w", pady=(0, 10))

        # Scrollable textbox for error logs
        log_textbox = ctk.CTkTextbox(content, height=180)
        log_textbox.pack(fill="both", expand=True, pady=(0, 15))
        log_textbox.insert("1.0", error_logs)
        log_textbox.configure(state="disabled") # Read only

        btn = ctk.CTkButton(
            content, 
            text="Selesai", 
            fg_color="#1f6aa5", 
            command=summary_win.destroy,
            width=100
        )
        btn.pack(anchor="e")
