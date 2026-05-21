import re

class Validation:
    @staticmethod
    def validate_name(name):
        """
        Validate student name.
        Must be a non-empty string, length >= 2, containing only letters, spaces, dots, commas, and apostrophes.
        """
        if not name or not isinstance(name, str):
            return False, "Nama tidak boleh kosong."
        
        name = name.strip()
        if len(name) < 2:
            return False, "Nama terlalu pendek (minimal 2 karakter)."
        
        if len(name) > 100:
            return False, "Nama terlalu panjang (maksimal 100 karakter)."

        # Regex for letters, spaces, dots, commas, apostrophes, and hyphens
        pattern = r"^[a-zA-Z\s\.,'\-]+$"
        if not re.match(pattern, name):
            return False, "Nama hanya boleh mengandung huruf, spasi, titik, koma, tanda hubung, atau tanda petik."
        
        return True, name

    @staticmethod
    def validate_grade(grade_str):
        """
        Validate student grade.
        Must be a number (float or int) between 0 and 100.
        """
        if grade_str is None or str(grade_str).strip() == "":
            return False, "Nilai tidak boleh kosong."
        
        try:
            # Replace comma with dot if user typed Indonesian decimal separator
            clean_grade = str(grade_str).replace(",", ".").strip()
            grade = float(clean_grade)
        except ValueError:
            return False, "Nilai harus berupa angka."

        if grade < 0 or grade > 100:
            return False, "Nilai harus berada di rentang 0 - 100."
        
        return True, round(grade, 2)

    @staticmethod
    def validate_nim(nim_str):
        """
        Validate NIM (Nomor Induk Mahasiswa).
        If provided, it should be alphanumeric/numeric and not overly long.
        """
        if not nim_str:
            return True, ""
        
        nim_str = str(nim_str).strip()
        if len(nim_str) > 30:
            return False, "NIM terlalu panjang (maksimal 30 karakter)."
        
        # NIM should generally be alphanumeric or contain typical signs like dash or dot
        pattern = r"^[a-zA-Z0-9\.\-]+$"
        if not re.match(pattern, nim_str):
            return False, "NIM hanya boleh berisi angka, huruf, tanda hubung (-), atau titik (.)"
        
        return True, nim_str

    @staticmethod
    def validate_class(class_str):
        """
        Validate Class/Kelas.
        If provided, it should be a reasonable string.
        """
        if not class_str:
            return True, ""
        
        class_str = str(class_str).strip()
        if len(class_str) > 20:
            return False, "Kelas terlalu panjang (maksimal 20 karakter)."
            
        pattern = r"^[a-zA-Z0-9\s\.\-\/]+$"
        if not re.match(pattern, class_str):
            return False, "Kelas hanya boleh berisi angka, huruf, spasi, tanda hubung, atau garis miring."
            
        return True, class_str
