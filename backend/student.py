class Student:
    def __init__(self, nama, nilai, nim=None, kelas=None, id=None):
        self.id = id
        self.nama = nama
        self.nilai = float(nilai)
        self.nim = nim if nim else ""
        self.kelas = kelas if kelas else ""

    def to_dict(self):
        return {
            "id": self.id,
            "nim": self.nim,
            "nama": self.nama,
            "nilai": self.nilai,
            "kelas": self.kelas
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            nama=data.get("nama"),
            nilai=data.get("nilai"),
            nim=data.get("nim"),
            kelas=data.get("kelas"),
            id=data.get("id")
        )

    def __repr__(self):
        return f"Student(ID={self.id}, Nama='{self.nama}', Nilai={self.nilai}, NIM='{self.nim}', Kelas='{self.kelas}')"
