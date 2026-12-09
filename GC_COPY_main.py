import os
import shutil
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

selected_files = []
copy_running = False


def choose_files():
    global selected_files
    if copy_running:
        return

    chosen = filedialog.askopenfilenames(title="Select files to copy")
    if chosen:
        selected_files = list(chosen)
        files_label.config(text=f"{len(selected_files)} file(s) selected")
        status_label.config(text="Ready to copy")
        progress_bar["value"] = 0
        progress_label.config(text="0%")


def choose_destination():
    if copy_running:
        return

    folder = filedialog.askdirectory(title="Choose destination folder")
    if folder:
        destination_var.set(folder)
        status_label.config(text="Destination selected")


def set_copy_finished(message, title="GC COPY"):
    global copy_running
    copy_running = False
    select_button.config(state="normal")
    destination_button.config(state="normal")
    start_button.config(state="normal")
    status_label.config(text=message)
    messagebox.showinfo(title, message)


def update_progress(percent, current, total):
    progress_bar["value"] = percent
    progress_label.config(text=f"{percent}%")
    status_label.config(text=f"Copying: {current} of {total} file(s)")


def copy_worker(files_to_copy, destination_folder):
    total_files = len(files_to_copy)
    total_bytes = 0
    copied_bytes = 0
    copied_count = 0
    skipped_count = 0
    errors = []

    try:
        sizes = {}
        for path in files_to_copy:
            try:
                sizes[path] = os.path.getsize(path)
                total_bytes += sizes[path]
            except OSError as exc:
                errors.append(f"{os.path.basename(path)}: {exc}")

        for index, source in enumerate(files_to_copy, start=1):
            if source not in sizes:
                continue

            target = os.path.join(destination_folder, os.path.basename(source))

            try:
                # Do not overwrite an existing file without the user's permission.
                if os.path.abspath(source) == os.path.abspath(target):
                    skipped_count += 1
                elif os.path.exists(target):
                    skipped_count += 1
                else:
                    shutil.copy2(source, target)
                    copied_count += 1

                copied_bytes += sizes[source]
            except OSError as exc:
                errors.append(f"{os.path.basename(source)}: {exc}")
                copied_bytes += sizes[source]

            if total_bytes:
                percent = int(copied_bytes * 100 / total_bytes)
            else:
                percent = int(index * 100 / max(total_files, 1))

            root.after(
                0,
                lambda p=percent, c=index, t=total_files:
                    update_progress(p, c, t)
            )

        if errors:
            summary = (
                f"Finished with some errors.\n\n"
                f"Copied: {copied_count}\n"
                f"Skipped: {skipped_count}\n"
                f"Errors: {len(errors)}\n\n"
                f"First error: {errors[0]}"
            )
            root.after(0, lambda msg=summary: set_copy_finished(msg, "GC COPY - Finished"))
        else:
            summary = (
                f"Copy completed!\n\n"
                f"Copied: {copied_count}\n"
                f"Skipped: {skipped_count}\n\n"
                f"Existing files were not overwritten."
            )
            root.after(0, lambda msg=summary: set_copy_finished(msg))

    except Exception as exc:
        root.after(0, lambda msg=str(exc): set_copy_finished(
            f"An unexpected error occurred:\n{msg}", "GC COPY - Error"
        ))


def start_copy():
    global copy_running

    if copy_running:
        return

    destination_folder = destination_var.get().strip()

    if not selected_files:
        messagebox.showwarning("GC COPY", "Please select at least one file.")
        return

    if not destination_folder or not os.path.isdir(destination_folder):
        messagebox.showwarning("GC COPY", "Please choose a valid destination folder.")
        return

    copy_running = True
    select_button.config(state="disabled")
    destination_button.config(state="disabled")
    start_button.config(state="disabled")
    progress_bar["value"] = 0
    progress_label.config(text="0%")
    status_label.config(text="Preparing copy...")

    files_snapshot = selected_files.copy()
    threading.Thread(
        target=copy_worker,
        args=(files_snapshot, destination_folder),
        daemon=True
    ).start()


root = tk.Tk()
root.title("GC COPY - Fast and Smart File Copy Software")
root.geometry("620x470")
root.minsize(520, 430)
root.configure(bg="#10121a")

title_label = tk.Label(
    root,
    text="GC COPY",
    font=("Arial", 34, "bold"),
    fg="#168cff",
    bg="#10121a"
)
title_label.pack(pady=(22, 4))

subtitle_label = tk.Label(
    root,
    text="FAST  •  SMART  •  RELIABLE",
    font=("Arial", 10, "bold"),
    fg="white",
    bg="#10121a"
)
subtitle_label.pack(pady=(0, 18))

select_button = tk.Button(
    root,
    text="SELECT FILES",
    command=choose_files,
    bg="#1769aa",
    fg="white",
    activebackground="#2385cf",
    activeforeground="white",
    width=28,
    pady=7
)
select_button.pack(pady=7)

files_label = tk.Label(
    root,
    text="No files selected",
    fg="#d9e2f2",
    bg="#10121a"
)
files_label.pack(pady=4)

destination_button = tk.Button(
    root,
    text="SELECT DESTINATION",
    command=choose_destination,
    bg="#1769aa",
    fg="white",
    activebackground="#2385cf",
    activeforeground="white",
    width=28,
    pady=7
)
destination_button.pack(pady=9)

destination_var = tk.StringVar(value="")
destination_label = tk.Label(
    root,
    textvariable=destination_var,
    fg="#d9e2f2",
    bg="#10121a",
    wraplength=560
)
destination_label.pack(pady=4)

progress_label = tk.Label(
    root,
    text="0%",
    font=("Arial", 22, "bold"),
    fg="#168cff",
    bg="#10121a"
)
progress_label.pack(pady=(15, 5))

progress_bar = ttk.Progressbar(
    root,
    orient="horizontal",
    mode="determinate",
    maximum=100,
    length=430
)
progress_bar.pack(pady=5)

start_button = tk.Button(
    root,
    text="START COPYING",
    command=start_copy,
    bg="#087bdb",
    fg="white",
    activebackground="#168cff",
    activeforeground="white",
    font=("Arial", 13, "bold"),
    width=28,
    pady=8
)
start_button.pack(pady=15)

status_label = tk.Label(
    root,
    text="Ready",
    fg="white",
    bg="#10121a"
)
status_label.pack(pady=5)

root.mainloop()
