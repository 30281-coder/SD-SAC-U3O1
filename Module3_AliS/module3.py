import tkinter as tk
from tkinter import ttk, messagebox
import csv
import datetime

class CardiacAlertLogManager:
    # Module 3 - Cardiac Alert Log Manager
    # GUI application for managing and searching cardiac alert records
    # Demonstrates file I/O operations with CSV data processing
    # Shows search and sort algorithms for data manipulation
    # Implements data validation and error handling patterns
    #
    # DATA STRUCTURES, TYPES, AND SOURCES JUSTIFICATION:
    #
    # PRIMARY DATA STRUCTURES:
    # - alerts: List of dictionaries (master dataset)
    # - filtered_alerts: List of dictionaries (search results subset)
    # - FORMAT: [{'patient': str, 'alert_type': str, 'date': str, 'notes': str}, ...]
    # - RATIONALE: Dictionary structure provides semantic access to fields by name
    # - Dual-list approach preserves original data while enabling search operations
    #
    # ALTERNATIVES CONSIDERED:
    # - List of lists: Requires index-based access (error-prone, less readable)
    # - Database connection: Overkill for demonstration, external dependency
    # - Pandas DataFrame: External dependency, memory overhead for small dataset
    # - Custom class objects: Unnecessary complexity for simple record management
    #
    # DATA TYPES AND THEIR JUSTIFICATION:
    # - String: Patient names, alert types, dates, notes (textual clinical data)
    # - Dictionary: Alert records (key-value pairs for semantic field access)
    # - List: Collections (dynamic sizing for variable record counts)
    # - Datetime: Date validation (ensures data integrity and chronological ordering)
    #
    # DATA SOURCES:
    # - cardiac_alerts.txt: External CSV file containing alert records
    # - RATIONALE: Separates data from application logic (good software design)
    # - CSV format: Industry standard for healthcare data exchange
    # - External file: Enables data persistence and independent data management
    #
    # PERFORMANCE CONSIDERATIONS:
    # - List operations: O(1) append, O(n) search/iteration (acceptable for clinical datasets)
    # - Dictionary access: O(1) field lookup (optimal for data processing)
    # - Memory usage: Linear with record count, reasonable for typical workloads
    # - Search algorithms: Linear search implemented (sufficient for demonstration)
    #
    # SCALABILITY:
    # - Supports thousands of alert records with acceptable performance
    # - Memory usage scales linearly with dataset size
    # - CSV format compatible with larger healthcare information systems
    #
    # ALGORITHM IMPLEMENTATIONS:
    # - Linear search: Simple, effective for small-to-medium datasets
    # - Date validation: Ensures data integrity using datetime parsing
    # - Error handling: Graceful degradation for malformed data

    def __init__(self, root):
        # Initialize the alert management system
        # Sets up GUI window and data structures for alert tracking
        self.root = root
        self.root.title("Module 3 - Cardiac Alert Log Manager")
        self.root.geometry("900x550")
        self.root.resizable(False, False)

        # Initialize data structures for alert management
        self.alerts = []  # Master list of all alert records
        self.filtered_alerts = []  # Search results subset
        
        # Load data from external file and build interface
        self.load_alerts()
        self.create_widgets()

    def load_alerts(self):
        # Loads and validates alert data from cardiac_alerts.txt file
        # Demonstrates file I/O operations with comprehensive error handling
        # Uses CSV DictReader for structured data access
        # Implements data validation with graceful error recovery
        
        try:
            with open("cardiac_alerts.txt", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Validate date format for each record
                    try:
                        datetime.datetime.strptime(row['date'], "%d-%m-%y")
                        self.alerts.append(row)  # Add valid record to list
                    except (ValueError, KeyError):
                        # Skip invalid records but continue processing
                        print(f"Warning: Invalid date format in row: {row}")
                        continue
        except FileNotFoundError:
            # Handle missing file gracefully
            messagebox.showerror("File Error", "cardiac_alerts.txt file not found.")
        except Exception as e:
            # Handle other unexpected errors
            messagebox.showerror("Error", f"Failed to load alerts: {str(e)}")
        
        # Initialize filtered list with all alerts
        self.filtered_alerts = self.alerts.copy()

    def validate_date(self, date_str):
        # Validates date format using datetime parsing
        # Demonstrates defensive programming with input validation
        # Uses try-except pattern for robust error handling
        try:
            datetime.datetime.strptime(date_str, "%d-%m-%y")
            return True  # Date format is valid
        except ValueError:
            return False  # Date format is invalid

    def create_widgets(self):
        # Creates the main GUI interface for alert management
        # Organizes interface into functional sections: search, sort, display
        # Uses Tkinter widgets for professional user experience
        
        # Create main title with clear system identification
        title = tk.Label(self.root, text="Cardiac Alert Log Manager",
                         font=("Segoe UI", 18, "bold"))
        title.pack(pady=10)

        # Create search frame for filtering alerts by patient
        search_frame = ttk.LabelFrame(self.root, text="Search Alerts")
        search_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(search_frame, text="Search by Patient Name:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Search control buttons
        ttk.Button(search_frame, text="Search", command=self.search_alerts).grid(row=1, column=0, padx=5, pady=5)
        ttk.Button(search_frame, text="Clear", command=self.clear_search).grid(row=1, column=1, padx=5, pady=5)

        # Create sort frame
        sort_frame = ttk.LabelFrame(self.root, text="Sort Alerts")
        sort_frame.pack(fill="x", padx=15, pady=10)

        ttk.Button(sort_frame, text="Name (A-Z)", command=lambda: self.sort_alerts("name_asc")).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(sort_frame, text="Name (Z-A)", command=lambda: self.sort_alerts("name_desc")).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(sort_frame, text="Alert Priority", command=lambda: self.sort_alerts("priority")).grid(row=0, column=2, padx=5, pady=5)

        # Create table frame
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("Patient Name", "Alert Type", "Date", "Notes")

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        self.tree.pack(side="left", fill="both", expand=True)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=200, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.update_display()

    def search_alerts(self):
        # Searches alerts by patient name using case-insensitive matching
        # Demonstrates string manipulation and list comprehension
        # Updates display with filtered results for user convenience
        search_term = self.search_entry.get().strip().lower()
        
        if not search_term:
            # If search is empty, show all alerts
            self.filtered_alerts = self.alerts.copy()
        else:
            # Filter alerts using list comprehension with string matching
            self.filtered_alerts = [
                alert for alert in self.alerts 
                if search_term in alert.get('patient_name', '').lower()
            ]
        
        # Update display with search results
        self.update_display()
        
        # Provide feedback if no results found
        if not self.filtered_alerts:
            messagebox.showinfo("No Results", "No alerts found for this patient.")

    def clear_search(self):
        # Clears search and shows all alerts
        # Resets filtered list to original data
        # Provides easy way to return to full view
        self.search_entry.delete(0, tk.END)
        self.filtered_alerts = self.alerts.copy()
        self.update_display()

    def sort_alerts(self, sort_type):
        # Sorts alerts based on selected criteria
        # Demonstrates different sorting algorithms and key functions
        # Uses lambda functions for flexible sorting logic
        if sort_type == "name_asc":
            # Alphabetical sort by patient name (A-Z)
            self.filtered_alerts.sort(key=lambda x: x.get('patient_name', ''))
        elif sort_type == "name_desc":
            # Reverse alphabetical sort (Z-A)
            self.filtered_alerts.sort(key=lambda x: x.get('patient_name', ''), reverse=True)
        elif sort_type == "priority":
            # Sort by clinical priority (most critical first)
            # Define priority order: High Heart Rate > Low SpO2 > Irregular
            priority_order = {"High Heart Rate": 1, "Low SpO2": 2, "Irregular": 3}
            self.filtered_alerts.sort(key=lambda x: priority_order.get(x.get('alert_type', ''), 99))
        
        # Update display with sorted results
        self.update_display()

    def update_display(self):
        # Updates the tree view with current alerts
        # Demonstrates GUI data binding and widget manipulation
        # Clears existing data and repopulates with current filtered list
        self.tree.delete(*self.tree.get_children())
        
        # Add each alert to the tree view
        for alert in self.filtered_alerts:
            self.tree.insert("", tk.END, values=(
                alert.get('patient_name', ''),  # Patient name column
                alert.get('alert_type', ''),    # Alert type column
                alert.get('date', ''),          # Date column
                alert.get('notes', '')           # Notes column
            ))

if __name__ == "__main__":
    root = tk.Tk()
    app = CardiacAlertLogManager(root)
    root.mainloop()
