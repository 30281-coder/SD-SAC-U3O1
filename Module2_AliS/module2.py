import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import csv
import datetime

class SpO2App:
    # Patient SpO2 Monitoring System - Module 2
    # GUI application for managing patient oxygen saturation data
    # Demonstrates event-driven programming with Tkinter framework
    # Shows object-oriented design with encapsulated data and methods
    # Provides comprehensive CRUD operations with data validation
    #
    # DATA STRUCTURES, TYPES, AND SOURCES JUSTIFICATION:
    #
    # PRIMARY DATA STRUCTURE:
    # - records: List of lists (2D array structure)
    # - FORMAT: [[name, spo2, date, time], [name, spo2, date, time], ...]
    # - RATIONALE: Simple, lightweight structure ideal for GUI display and CSV operations
    # - ALTERNATIVES CONSIDERED:
    #   * List of dictionaries: More memory overhead, slower iteration for display
    #   * Custom class objects: Excessive complexity for simple data storage
    #   * Pandas DataFrame: External dependency overhead for small dataset
    #
    # DATA TYPES AND THEIR JUSTIFICATION:
    # - String: Patient names, dates, times (textual data for display and file I/O)
    # - Integer: SpO2 values (whole numbers representing percentage saturation)
    # - List: Records container (dynamic sizing for CRUD operations)
    # - Tkinter widgets: GUI components (standard for desktop applications)
    #
    # DATA SOURCES:
    # - CSV files for import/export operations
    # - User input through GUI forms
    # - RATIONALE: Industry-standard format for healthcare data exchange
    # - CSV provides human-readable, platform-independent data storage
    #
    # PERFORMANCE CONSIDERATIONS:
    # - List operations: O(1) append, O(n) search (acceptable for small datasets)
    # - Memory efficiency: Minimal overhead compared to object-based approaches
    # - GUI responsiveness: Fast iteration for Treeview display updates
    #
    # SCALABILITY:
    # - Linear growth in memory usage with record count
    # - Suitable for typical clinical workloads (hundreds to thousands of records)
    # - CSV format ensures compatibility with larger healthcare systems
    #
    # GUI ARCHITECTURE:
    # - Tkinter framework: Cross-platform, included in Python standard library
    # - Treeview widget: Efficient display of tabular data with sorting capabilities
    # - Frame-based layout: Modular design for maintainability and extensibility
    
    def __init__(self, root):
        # Initialize the main application window and core data structures
        # Sets up GUI properties and prepares data storage
        self.root = root
        self.root.title("Patient SpO2 Monitoring System - Module 2")
        self.root.geometry("900x520")
        self.root.resizable(False, False)

        self.records = []  # Primary data structure: list of patient records
        # Each record: [name, spo2, date, time] - simple list for easy GUI display

        # Build the user interface components
        self.create_widgets()

    def create_widgets(self):
        # Creates the main GUI interface components
        # Demonstrates GUI layout management with frames and grid system
        # Organizes interface into logical sections: input, controls, display
        
        # Create main title with professional formatting
        title = tk.Label(self.root, text="Patient SpO2 Monitoring System",
                         font=("Segoe UI", 20, "bold"))
        title.pack(pady=10)

        # Create input frame for data entry - uses LabelFrame for grouping
        input_frame = ttk.LabelFrame(self.root, text="Patient Data Entry")
        input_frame.pack(fill="x", padx=15, pady=10)

        # Create input labels with consistent positioning
        ttk.Label(input_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ttk.Label(input_frame, text="SpO₂ (%):").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Label(input_frame, text="Date (DD-MM-YY):").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        ttk.Label(input_frame, text="Time (HH:MM):").grid(row=1, column=2, padx=5, pady=5, sticky="w")

        # Create entry widgets for user input with appropriate widths
        self.name_entry = ttk.Entry(input_frame, width=25)
        self.spo2_entry = ttk.Entry(input_frame, width=10)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.time_entry = ttk.Entry(input_frame, width=10)

        # Position entry widgets in grid layout
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)
        self.spo2_entry.grid(row=0, column=3, padx=5, pady=5)
        self.date_entry.grid(row=1, column=1, padx=5, pady=5)
        self.time_entry.grid(row=1, column=3, padx=5, pady=5)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Add Record", width=15, command=self.add_record).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Edit Selected", width=15, command=self.edit_selected).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Delete Selected", width=15, command=self.delete_selected).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Load CSV", width=15, command=self.load_csv).grid(row=0, column=3, padx=5)
        ttk.Button(btn_frame, text="Save CSV", width=15, command=self.save_csv).grid(row=0, column=4, padx=5)
        ttk.Button(btn_frame, text="Export XML", width=15, command=self.export_xml).grid(row=0, column=5, padx=5)

        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("Name", "SpO₂", "Date", "Time")

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        self.tree.pack(side="left", fill="both", expand=True)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=200, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

    # ------------------ Validation ------------------

    def validate_input(self, name, spo2, date, time):
        # Validates all input fields with comprehensive error checking
        # Demonstrates defensive programming with multi-layer validation
        # Implements reasonableness checks for clinical data ranges
        
        # Presence check: ensures all required fields are filled
        if not all([name, spo2, date, time]):
            return "All fields must be filled."

        # Type and range validation for SpO2 with physiological constraints
        try:
            spo2 = int(spo2)
            # SpO2 physiological range: 50-100% (below 50% is incompatible with life)
            if not (50 <= spo2 <= 100):
                return "SpO₂ must be between 50 and 100."
        except ValueError:
            return "SpO₂ must be a whole number."

        # Date format validation using datetime parsing
        try:
            datetime.datetime.strptime(date, "%d-%m-%y")
        except ValueError:
            return "Date must be DD-MM-YY."

        # Time format validation for 24-hour clock
        try:
            datetime.datetime.strptime(time, "%H:%M")
        except ValueError:
            return "Time must be HH:MM (24-hour)."

        return None  # Return None to indicate successful validation

    # ------------------ Core Functions ------------------

    def add_record(self):
        # Adds new patient record after validation
        name = self.name_entry.get().strip()
        spo2 = self.spo2_entry.get().strip()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()

        # Validate input before adding record
        error = self.validate_input(name, spo2, date, time)
        if error:
            messagebox.showerror("Input Error", error)
            return

        # Create and add record to system
        record = [name, spo2, date, time]
        self.records.append(record)
        self.tree.insert("", tk.END, values=record)

        # Clear input fields for next entry
        self.clear_entries()

    def edit_selected(self):
        # Edits selected record by loading it into input fields
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a record to edit.")
            return

        for item in selected:
            index = self.tree.index(item)
            record = self.records[index]
            
            # Load selected record data into entry fields
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, record[0])
            self.spo2_entry.delete(0, tk.END)
            self.spo2_entry.insert(0, record[1])
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, record[2])
            self.time_entry.delete(0, tk.END)
            self.time_entry.insert(0, record[3])
            
            # Remove old record from system
            self.tree.delete(item)
            self.records.pop(index)

    def delete_selected(self):
        # Deletes selected records from the system
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a record to delete.")
            return

        for item in selected:
            index = self.tree.index(item)
            self.tree.delete(item)
            self.records.pop(index)

    def clear_entries(self):
        self.name_entry.delete(0, tk.END)
        self.spo2_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.time_entry.delete(0, tk.END)

    # ------------------ CSV ------------------

    def load_csv(self):
        # Loads patient records from CSV file with format validation
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not path:
            return

        try:
            with open(path, newline="", encoding="utf-8-sig") as file:
                reader = csv.reader(file)
                header = next(reader, None)

                # Validate CSV header format
                expected = ["patient_name", "spo2", "date", "time"]
                if [h.lower() for h in header] != expected:
                    messagebox.showerror("Format Error",
                                             f"Invalid CSV format.\n\nExpected:\n{expected}\n\nFound:\n{header}")
                    return

                # Clear existing data and load new records
                self.records.clear()
                self.tree.delete(*self.tree.get_children())

                for row in reader:
                    if len(row) == 4:
                        self.records.append(row)
                        self.tree.insert("", tk.END, values=row)

            messagebox.showinfo("Success", "CSV loaded successfully.")

        except Exception as e:
            messagebox.showerror("Unexpected Error", str(e))

    def save_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV Files", "*.csv")])
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["patient_name", "spo2", "date", "time"])
                writer.writerows(self.records)

            messagebox.showinfo("Saved", "CSV saved successfully.")

        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    # ------------------ XML ------------------

    def export_xml(self):
        path = filedialog.asksaveasfilename(defaultextension=".xml",
                                            filetypes=[("XML Files", "*.xml")])
        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write("<patients>\n")
                for r in self.records:
                    file.write(f'  <patient name="{r[0]}">\n')
                    file.write(f"    <spo2>{r[1]}</spo2>\n")
                    file.write(f"    <date>{r[2]}</date>\n")
                    file.write(f"    <time>{r[3]}</time>\n")
                    file.write("  </patient>\n")
                file.write("</patients>")

            messagebox.showinfo("Exported", "XML file exported successfully.")

        except Exception as e:
            messagebox.showerror("Export Error", str(e))


# ------------------ Run App ------------------

if __name__ == "__main__":
    root = tk.Tk()
    app = SpO2App(root)
    root.mainloop()
