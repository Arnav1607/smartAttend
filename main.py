"""
main.py – SmartAttend v2.0
Entry point.  Run:  python main.py
"""

from tkinter import Tk
from login_window import LoginWindow

if __name__ == "__main__":
    root = Tk()
    LoginWindow(root)
    root.mainloop()
