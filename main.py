import os
import json
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from send2trash import send2trash
import scanner

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

SETTINGS_FILE = "settings.json"

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Duplicate File Sweeper")
        self.geometry("900x700")
        self.minsize(600, 500)
        
        self.selected_folder = ""
        self.duplicates = [] 
        self.file_checkboxes = [] 
        
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        # Main layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- 1. Settings Frame ---
        self.settings_frame = ctk.CTkFrame(self)
        self.settings_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        self.settings_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Name Filter
        self.name_var = ctk.BooleanVar(value=True)
        self.name_checkbox = ctk.CTkCheckBox(self.settings_frame, text="Name Match (min characters):", variable=self.name_var)
        self.name_checkbox.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        self.name_chars_entry = ctk.CTkEntry(self.settings_frame, width=60)
        self.name_chars_entry.insert(0, "5")
        self.name_chars_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # Size Filter
        self.size_var = ctk.BooleanVar(value=True)
        self.size_checkbox = ctk.CTkCheckBox(self.settings_frame, text="Size Match (tolerance):", variable=self.size_var)
        self.size_checkbox.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.size_tol_entry = ctk.CTkEntry(self.settings_frame, width=60)
        self.size_tol_entry.insert(0, "0")
        self.size_tol_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        self.size_unit_var = ctk.StringVar(value="Bytes")
        self.size_unit_menu = ctk.CTkOptionMenu(self.settings_frame, values=["Bytes", "KB", "MB"], variable=self.size_unit_var)
        self.size_unit_menu.grid(row=1, column=2, padx=10, pady=10, sticky="w")

        # Hash Filter (Extra Safety)
        self.hash_var = ctk.BooleanVar(value=False)
        self.hash_checkbox = ctk.CTkCheckBox(self.settings_frame, text="Strict Content Match (Hash - Slower but Safe)", variable=self.hash_var)
        self.hash_checkbox.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="w")

        # --- 2. Action Frame ---
        self.action_frame = ctk.CTkFrame(self)
        self.action_frame.grid(row=1, column=0, padx=20, pady=0, sticky="ew")
        self.action_frame.grid_columnconfigure(1, weight=1)

        self.btn_select = ctk.CTkButton(self.action_frame, text="Select Folder", command=self.select_folder)
        self.btn_select.grid(row=0, column=0, padx=10, pady=10)

        self.lbl_folder = ctk.CTkLabel(self.action_frame, text="No folder selected", text_color="gray")
        self.lbl_folder.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        self.btn_scan = ctk.CTkButton(self.action_frame, text="Scan", command=self.start_scan, fg_color="green", hover_color="darkgreen")
        self.btn_scan.grid(row=0, column=2, padx=10, pady=10)

        self.btn_scan_delete = ctk.CTkButton(self.action_frame, text="Scan & Auto Delete", command=self.start_scan_delete, fg_color="red", hover_color="darkred")
        self.btn_scan_delete.grid(row=0, column=3, padx=10, pady=10)

        # --- 3. Results Frame ---
        self.results_frame = ctk.CTkScrollableFrame(self, label_text="Scan Results")
        self.results_frame.grid(row=2, column=0, padx=20, pady=20, sticky="nsew")

        # --- 4. Bottom Frame ---
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.bottom_frame.grid_columnconfigure(0, weight=1)

        self.lbl_status = ctk.CTkLabel(self.bottom_frame, text="Ready.")
        self.lbl_status.grid(row=0, column=0, sticky="w")

        self.btn_delete = ctk.CTkButton(self.bottom_frame, text="Move Selected to Trash", fg_color="red", hover_color="darkred", command=self.delete_selected)
        self.btn_delete.grid(row=0, column=1, sticky="e")

    def load_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    settings = json.load(f)
                    self.name_var.set(settings.get("name_var", True))
                    self.name_chars_entry.delete(0, 'end')
                    self.name_chars_entry.insert(0, str(settings.get("name_chars", 5)))
                    
                    self.size_var.set(settings.get("size_var", True))
                    self.size_tol_entry.delete(0, 'end')
                    self.size_tol_entry.insert(0, str(settings.get("size_tol", 0)))
                    self.size_unit_var.set(settings.get("size_unit", "Bytes"))
                    
                    self.hash_var.set(settings.get("hash_var", False))
            except Exception as e:
                print(f"Error loading settings: {e}")

    def save_settings(self):
        settings = {
            "name_var": self.name_var.get(),
            "name_chars": self.name_chars_entry.get(),
            "size_var": self.size_var.get(),
            "size_tol": self.size_tol_entry.get(),
            "size_unit": self.size_unit_var.get(),
            "hash_var": self.hash_var.get()
        }
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(settings, f)
        except Exception as e:
            print(f"Error saving settings: {e}")

    def select_folder(self):
        folder = filedialog.askdirectory(title="Select Folder to Scan")
        if folder:
            self.selected_folder = folder
            self.lbl_folder.configure(text=self.selected_folder)

    def get_tolerance_bytes(self):
        try:
            val = float(self.size_tol_entry.get())
        except ValueError:
            return 0
            
        unit = self.size_unit_var.get()
        if unit == "KB":
            return int(val * 1024)
        elif unit == "MB":
            return int(val * 1024 * 1024)
        return int(val)

    def get_name_chars(self):
        try:
            return int(self.name_chars_entry.get())
        except ValueError:
            return 5

    def start_scan_delete(self):
        if not self.selected_folder:
            messagebox.showwarning("Warning", "Please select a folder first.")
            return

        use_name = self.name_var.get()
        use_size = self.size_var.get()
        
        if not use_name and not use_size:
            messagebox.showwarning("Warning", "Please select at least one filter criteria (Name or Size).")
            return
            
        confirm = messagebox.askyesno("Confirm Auto Delete", "Are you sure you want to scan and IMMEDIATELY move all found duplicates (keeping one original per group) to the Trash?")
        if not confirm:
            return

        self.auto_delete = True
        self._prepare_scan("Scanning and Deleting... Please wait.")

    def start_scan(self):
        if not self.selected_folder:
            messagebox.showwarning("Warning", "Please select a folder first.")
            return

        use_name = self.name_var.get()
        use_size = self.size_var.get()
        
        if not use_name and not use_size:
            messagebox.showwarning("Warning", "Please select at least one filter criteria (Name or Size).")
            return

        self.auto_delete = False
        self._prepare_scan("Scanning... Please wait.")

    def _prepare_scan(self, status_msg):
        self.save_settings()
        self.btn_scan.configure(state="disabled")
        if hasattr(self, 'btn_scan_delete'):
            self.btn_scan_delete.configure(state="disabled")
        self.lbl_status.configure(text=status_msg)
        
        # Clear results
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.file_checkboxes.clear()

        # Run in thread
        threading.Thread(target=self.run_scan, daemon=True).start()

    def run_scan(self):
        try:
            name_chars = self.get_name_chars()
            tol_bytes = self.get_tolerance_bytes()
            
            duplicates = scanner.find_duplicates(
                directory=self.selected_folder,
                use_name_match=self.name_var.get(),
                name_chars=name_chars,
                use_size_match=self.size_var.get(),
                size_tolerance_bytes=tol_bytes,
                use_hash_match=self.hash_var.get()
            )
            if getattr(self, 'auto_delete', False):
                self.after(0, self.auto_delete_results, duplicates)
            else:
                self.after(0, self.display_results, duplicates)
        except Exception as e:
            self.after(0, self.scan_error, str(e))

    def display_results(self, duplicates):
        self.btn_scan.configure(state="normal")
        if hasattr(self, 'btn_scan_delete'):
            self.btn_scan_delete.configure(state="normal")
        
        if not duplicates:
            self.lbl_status.configure(text="Scan complete. No duplicates found.")
            return

        total_groups = len(duplicates)
        total_files = sum(len(g) for g in duplicates)
        
        MAX_GROUPS = 100
        MAX_FILES = 500
        
        shown_groups = 0
        shown_files = 0
        
        for i, group in enumerate(duplicates):
            if shown_groups >= MAX_GROUPS or shown_files >= MAX_FILES:
                warning_label = ctk.CTkLabel(self.results_frame, text=f"... and {total_groups - shown_groups} more groups not shown to prevent app freezing.", text_color="orange")
                warning_label.pack(anchor="w", pady=10)
                break
                
            group_label = ctk.CTkLabel(self.results_frame, text=f"Group {i+1} ({len(group)} files)", font=ctk.CTkFont(weight="bold"))
            group_label.pack(anchor="w", pady=(10, 0))
            
            # Leave the first file unchecked, check the rest for deletion
            for j, filepath in enumerate(group):
                var = tk.BooleanVar(value=(j > 0)) # True for all but first
                chk = ctk.CTkCheckBox(self.results_frame, text=filepath, variable=var)
                chk.pack(anchor="w", padx=20, pady=2)
                self.file_checkboxes.append((filepath, var, chk))
                shown_files += 1
                
            shown_groups += 1

        self.lbl_status.configure(text=f"Scan complete. Found {total_groups} duplicate groups ({total_files} files).")

    def auto_delete_results(self, duplicates):
        self.btn_scan.configure(state="normal")
        if hasattr(self, 'btn_scan_delete'):
            self.btn_scan_delete.configure(state="normal")
            
        if not duplicates:
            self.lbl_status.configure(text="Scan complete. No duplicates found.")
            messagebox.showinfo("Result", "No duplicates found.")
            return
            
        success_count = 0
        for group in duplicates:
            # Skip the first file (keep it), delete the rest
            for j in range(1, len(group)):
                path = group[j]
                try:
                    send2trash(path)
                    success_count += 1
                except Exception as e:
                    print(f"Failed to trash {path}: {e}")
                    
        self.lbl_status.configure(text=f"Auto Delete complete. Moved {success_count} files to Trash.")
        messagebox.showinfo("Success", f"Scan finished. Successfully moved {success_count} files to Trash.")

    def scan_error(self, err):
        self.btn_scan.configure(state="normal")
        if hasattr(self, 'btn_scan_delete'):
            self.btn_scan_delete.configure(state="normal")
        self.lbl_status.configure(text="Error during scan.")
        messagebox.showerror("Scan Error", err)

    def delete_selected(self):
        to_delete = [path for path, var, chk in self.file_checkboxes if var.get()]
        if not to_delete:
            messagebox.showinfo("Info", "No files selected for deletion.")
            return
            
        confirm = messagebox.askyesno("Confirm", f"Move {len(to_delete)} files to Trash?")
        if confirm:
            success_count = 0
            for path in to_delete:
                try:
                    send2trash(path)
                    success_count += 1
                except Exception as e:
                    print(f"Failed to trash {path}: {e}")
                    
            messagebox.showinfo("Success", f"Successfully moved {success_count} files to Trash.")
            
            # Re-scan to refresh view
            self.start_scan()

if __name__ == "__main__":
    app = App()
    
    # Ensure graceful exit on Mac
    def on_closing():
        app.save_settings()
        app.destroy()
        
    app.protocol("WM_DELETE_WINDOW", on_closing)
    app.mainloop()
