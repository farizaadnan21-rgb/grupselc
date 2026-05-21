import os
import pandas as pd
from utils.validation import Validation

class FileHandler:
    # Column mapping keywords (lowercase)
    NAMA_KEYWORDS = ['nama', 'name', 'student name', 'nama mahasiswa', 'student_name', 'mahasiswa']
    NILAI_KEYWORDS = ['nilai', 'grade', 'score', 'nilai mahasiswa', 'point', 'marks', 'hasil']
    NIM_KEYWORDS = ['nim', 'npm', 'student id', 'id', 'nomor induk', 'no induk', 'no. induk']
    KELAS_KEYWORDS = ['kelas', 'class', 'rombel', 'ruang', 'group']

    @classmethod
    def _find_column(cls, df_cols, keywords):
        """Find a column in df_cols that matches one of the keywords."""
        for col in df_cols:
            col_lower = str(col).lower().strip()
            if col_lower in keywords:
                return col
            # Check partial match
            for kw in keywords:
                if kw in col_lower:
                    return col
        return None

    @classmethod
    def import_file(cls, file_path):
        """
        Import students from Excel (.xlsx) or CSV file.
        
        Returns:
        - dict with keys:
          "success": bool,
          "data": List of dicts (for new students),
          "errors": List of str (error logs),
          "message": str (summary message)
        """
        if not os.path.exists(file_path):
            return {
                "success": False,
                "data": [],
                "errors": [f"File tidak ditemukan: {file_path}"],
                "message": "File tidak ditemukan."
            }

        ext = os.path.splitext(file_path)[1].lower()
        if ext not in ['.csv', '.xlsx']:
            return {
                "success": False,
                "data": [],
                "errors": ["Format file tidak didukung. Gunakan .csv atau .xlsx."],
                "message": "Format file tidak didukung."
            }

        try:
            if ext == '.csv':
                # Try UTF-8 first, fallback to ISO-8859-1 or cp1252
                try:
                    df = pd.read_csv(file_path)
                except UnicodeDecodeError:
                    df = pd.read_csv(file_path, encoding='latin-1')
            else:
                df = pd.read_excel(file_path)
        except Exception as e:
            return {
                "success": False,
                "data": [],
                "errors": [f"Gagal membaca file: {str(e)}"],
                "message": f"Gagal membaca file: {str(e)}"
            }

        df_cols = df.columns.tolist()
        
        # Match columns to keywords
        col_nama = cls._find_column(df_cols, cls.NAMA_KEYWORDS)
        col_nilai = cls._find_column(df_cols, cls.NILAI_KEYWORDS)
        col_nim = cls._find_column(df_cols, cls.NIM_KEYWORDS)
        col_kelas = cls._find_column(df_cols, cls.KELAS_KEYWORDS)

        # Check required columns
        missing = []
        if not col_nama:
            missing.append("Nama (misal: 'nama', 'name')")
        if not col_nilai:
            missing.append("Nilai (misal: 'nilai', 'grade')")

        if missing:
            return {
                "success": False,
                "data": [],
                "errors": [f"Kolom wajib tidak ditemukan: {', '.join(missing)}"],
                "message": "Kolom wajib tidak ditemukan. Pastikan file memiliki kolom Nama dan Nilai."
            }

        success_students = []
        errors = []

        # Iterate rows
        for index, row in df.iterrows():
            row_num = index + 2 # 1-indexed Excel row starts from 1 + 1 (header)
            
            raw_nama = row[col_nama]
            raw_nilai = row[col_nilai]
            raw_nim = row[col_nim] if col_nim is not None else None
            raw_kelas = row[col_kelas] if col_kelas is not None else None

            # Check if name is NaN/Null
            if pd.isna(raw_nama):
                errors.append(f"Baris {row_num}: Nama kosong.")
                continue
            
            # Validate Name
            ok_name, res_name = Validation.validate_name(str(raw_nama))
            if not ok_name:
                errors.append(f"Baris {row_num}: {res_name} (Nilai mentah: '{raw_nama}')")
                continue

            # Validate Grade
            if pd.isna(raw_nilai):
                errors.append(f"Baris {row_num} (Nama: {res_name}): Nilai kosong.")
                continue
            
            ok_grade, res_grade = Validation.validate_grade(raw_nilai)
            if not ok_grade:
                errors.append(f"Baris {row_num} (Nama: {res_name}): {res_grade} (Nilai mentah: '{raw_nilai}')")
                continue

            # Validate NIM (Optional)
            res_nim = ""
            if raw_nim is not None and not pd.isna(raw_nim):
                # Convert float nim like 12345.0 to string 12345
                if isinstance(raw_nim, float) and raw_nim.is_integer():
                    raw_nim = int(raw_nim)
                ok_nim, val_nim = Validation.validate_nim(str(raw_nim))
                if ok_nim:
                    res_nim = val_nim
                else:
                    errors.append(f"Baris {row_num} (Nama: {res_name}): NIM tidak valid - {val_nim}")
                    continue

            # Validate Class (Optional)
            res_kelas = ""
            if raw_kelas is not None and not pd.isna(raw_kelas):
                if isinstance(raw_kelas, float) and raw_kelas.is_integer():
                    raw_kelas = int(raw_kelas)
                ok_kelas, val_kelas = Validation.validate_class(str(raw_kelas))
                if ok_kelas:
                    res_kelas = val_kelas
                else:
                    errors.append(f"Baris {row_num} (Nama: {res_name}): Kelas tidak valid - {val_kelas}")
                    continue

            # Add to list
            success_students.append({
                "nama": res_name,
                "nilai": res_grade,
                "nim": res_nim,
                "kelas": res_kelas
            })

        total_parsed = len(success_students)
        total_failed = len(errors)
        
        msg = f"Berhasil mengimpor {total_parsed} data mahasiswa."
        if total_failed > 0:
            msg += f" {total_failed} baris gagal diimpor."

        return {
            "success": total_parsed > 0,
            "data": success_students,
            "errors": errors,
            "message": msg
        }
