import sys
import os

# Ensure the current directory is in python module search path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.app import StudentGroupingApp

def main():
    try:
        app = StudentGroupingApp()
        app.mainloop()
    except Exception as e:
        print(f"Terjadi kesalahan saat menjalankan aplikasi: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
