
import tkinter as tk
from tkinter import filedialog, messagebox
import shutil
import os
import threading

files = []

def choose_files():
    global files
    files = list(filedialog.askopenfilenames())
    if files:
        status.config(text=f"{len(files)} files selected")

def choose_folder():
    folder = filedialog.askdirectory()
    destination.config(text=folder)

def start_copy():
    folder = destination.cget("text")
    if not files or folder == "Choose destination":
        messagebox.showwarning("GC COPY", "Select files and destination first")
        return
    threading.Thread(target=copy_files, args=(folder,), daemon=True).start()

def copy_files(folder):
    total = sum(os.path.getsize(f) for f in files)
    copied = 0
    try:
        for file in files:
            target = os.path.join(folder, os.path.basename(file))
            shutil.copy2(file, target)
            copied += os.path.getsize(file)
            percent = int(copied / total * 100) if total else 100
            root.after(0, lambda p=percent: progress.config(text=f"{p}%"))
        root.after(0, lambda: status.config(text="COPY COMPLETED!"))
    except Exception as e:
        root.after(0, lambda: messagebox.showerror("Copy Error", str(e)))

root = tk.Tk()
root.title("GC COPY")
root.geometry("600x450")
root.configure(bg="#10121a")

tk.Label(root, text="GC COPY", font=("Arial", 36, "bold"),
         fg="#168cff", bg="#10121a").pack(pady=25)

tk.Label(root, text="FAST • SMART • RELIABLE",
         fg="white", bg="#10121a").pack()

tk.Button(root, text="SELECT FILES", command=choose_files,
          bg="#1769aa", fg="white", width=25).pack(pady=15)

tk.Button(root, text="SELECT DESTINATION", command=choose_folder,
          bg="#1769aa", fg="white", width=25).pack(pady=5)

destination = tk.Label(root, text="Choose destination",
                       fg="white", bg="#10121a")
destination.pack(pady=10)

progress = tk.Label(root, text="0%", font=("Arial", 24, "bold"),
                    fg="#168cff", bg="#10121a")
progress.pack(pady=15)

tk.Button(root, text="START COPYING", command=start_copy,
          bg="#087bdb", fg="white", font=("Arial", 14, "bold"),
          width=25).pack(pady=10)

status = tk.Label(root, text="Ready",
                  fg="white", bg="#10121a")
status.pack(pady=10)

root.mainloop()
