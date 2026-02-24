import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import datetime
import random
import xml.etree.ElementTree as ET
import os

class HeartMonitor:
    # Manages heart rate monitoring for individual patients
    # Encapsulates patient data and monitoring logic in a single object
    # Demonstrates OOP principle of encapsulation by bundling data and methods
    
    def __init__(self, patient_name, current_hr, max_safe_hr):
        # Initialize heart monitor with patient-specific data
        # Sets up initial status based on current heart rate vs safe limit
        self.patient_name = patient_name
        self.current_hr = current_hr
        self.max_safe_hr = max_safe_hr
        self.status = "Normal" if current_hr <= max_safe_hr else "Alert"
    
    def update_heart_rate(self, new_hr):
        # Updates heart rate and automatically checks alert status
        # Demonstrates encapsulation by hiding status calculation logic
        self.current_hr = new_hr
        self.status = "Normal" if new_hr <= self.max_safe_hr else "Alert"
    
    def simulate_hourly_change(self):
        # Simulates realistic heart rate fluctuations over time
        # Uses random variation within physiological bounds (±5 bpm)
        # Returns new heart rate for tracking purposes
        # Simulates realistic heart rate fluctuation over time
        change = random.randint(-5, 5)  # Random change -5 to +5 bpm
        new_hr = self.current_hr + change
        new_hr = max(40, min(200, new_hr))  # Keep within realistic bounds
        self.update_heart_rate(new_hr)
        return new_hr

class SpO2Sensor:
    # Manages SpO2 (blood oxygen saturation) monitoring for patients
    # Encapsulates sensor data and simulation logic
    # Demonstrates single responsibility principle by focusing only on SpO2 operations
    
    def __init__(self, patient_name, current_spo2):
        # Initialize SpO2 sensor with patient data
        # Sets initial status based on normal SpO2 range (95-100%)
        self.patient_name = patient_name
        self.current_spo2 = current_spo2
        self.status = "Normal" if current_spo2 >= 95 else "Low"
        self.active = True  # Controls whether sensor is actively monitoring
        self.last_updated = datetime.datetime.now().strftime("%H:%M")
    
    def update_spo2(self, new_spo2):
        # Updates SpO2 reading and determines status
        # Status logic: Normal (95-100%), Low (80-94%), Critical (<80%)
        self.current_spo2 = new_spo2
        if new_spo2 >= 95:
            self.status = "Normal"
        elif new_spo2 >= 80:
            self.status = "Low"
        else:
            self.status = "Critical"

    def simulate_reading(self):
        if not self.active:
            return self.current_spo2
        
        # Simulate random SpO₂ change (-2 to +2)
        change = random.randint(-2, 2)
        new_spo2 = self.current_spo2 + change
        new_spo2 = max(80, min(100, new_spo2))  # Keep within realistic bounds
        self.update_spo2(new_spo2)
        self.last_updated = datetime.datetime.now().strftime("%H:%M")
        return new_spo2
    
    def toggle_active(self):
        self.active = not self.active

class AlertNotification:
    # Manages alert notifications for heart rate and SpO2 issues
    # Demonstrates data encapsulation by bundling alert information
    # Provides structured approach to tracking and resolving clinical alerts
    
    def __init__(self, alert_type, patient_name, notes):
        # Create new alert with timestamp and tracking information
        # Automatically records when alert was generated
        self.alert_type = alert_type  # Type: "Heart Rate" or "SpO2"
        self.patient_name = patient_name  # Patient who triggered alert
        self.timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        self.notes = notes  # Detailed description of alert condition
        self.resolved = False  # Tracks whether alert has been addressed

class AutomatedHeartMonitoringSystem:
    # Main system that coordinates heart rate, SpO2, and alert management
    # Demonstrates facade pattern by providing simple interface to complex subsystems
    # Manages multiple monitors, sensors, and alerts in unified system
    # Shows composition by containing and coordinating multiple object types
    # 
    # DATA SOURCES:
    # - Imports patient data from CSV files (Patients - Sheet1.csv)
    # - Exports alerts to CSV and XML formats
    # - Handles file I/O operations with user confirmation
    #
    # DATA STRUCTURES:
    # - heart_monitors: List of HeartMonitor objects for patient HR tracking
    # - spo2_sensors: List of SpO2Sensor objects for oxygen monitoring
    # - alerts: List of AlertNotification objects for clinical alerts
    #
    # OOP FEATURES:
    # - Encapsulation: Bundles data and methods in cohesive classes
    # - Composition: Contains and coordinates multiple object types
    # - Facade Pattern: Simplifies interface to complex subsystems

    def __init__(self, root):
        # Initialize the main monitoring system interface
        # Sets up GUI window and data structures for tracking
        self.root = root
        self.root.title("Automated Heart Monitoring Control System")
        self.root.geometry("1000x650")
        self.root.resizable(False, False)

        # Initialize data structures to manage system components
        self.heart_monitors = []  # List of HeartMonitor objects
        self.spo2_sensors = []  # List of SpO2Sensor objects
        self.alerts = []  # List of AlertNotification objects
        
        # Simulation control variables
        self.simulation_running = False
        self.hr_tree = None
        self.spo2_tree = None
        
        # Create the main navigation menu
        self.create_main_menu()

    def import_patients_from_csv(self):
        """
        Import patient data from CSV file
        DATA SOURCE: Reads from CSV files with patient data
        Expected format: Any CSV with patient name and SpO2 columns
        Flexible column matching for various CSV formats
        """
        file_path = filedialog.askopenfilename(
            title="Select Patient CSV File",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
            
        try:
            with open(file_path, 'r', newline='') as csvfile:
                reader = csv.DictReader(csvfile)
                imported_count = 0
                
                # Debug: Show available columns (clean BOM characters)
                if reader.fieldnames:
                    cleaned_fields = [field.strip().lstrip('\ufeff').lstrip('ï»¿') for field in reader.fieldnames]
                    print(f"CSV columns found: {cleaned_fields}")
                    # Update fieldnames with cleaned versions
                    reader.fieldnames = cleaned_fields
                
                for row in reader:
                    try:
                        # Try multiple possible column names for flexibility
                        # Clean BOM characters from keys as well
                        def clean_key(key):
                            return key.strip().lstrip('\ufeff').lstrip('ï»¿')
                        
                        patient_name = (row.get(clean_key('patient_name'), '') or 
                                      row.get(clean_key('Patient Name'), '') or 
                                      row.get(clean_key('name'), '') or 
                                      row.get(clean_key('Name'), '') or 
                                      row.get(clean_key('patient'), '')).strip()
                        
                        spo2_str = (row.get(clean_key('spo2'), '') or 
                                  row.get(clean_key('SpO2'), '') or 
                                  row.get(clean_key('sp02'), '') or 
                                  row.get(clean_key('oxygen'), '') or 
                                  row.get(clean_key('oxygen_saturation'), ''))
                        
                        if patient_name and spo2_str:
                            spo2 = int(spo2_str)
                            
                            if 70 <= spo2 <= 100:
                                # Create SpO2 sensor for imported patient
                                sensor = SpO2Sensor(patient_name, spo2)
                                self.spo2_sensors.append(sensor)
                                imported_count += 1
                                print(f"Imported: {patient_name}, SpO2: {spo2}%")
                            else:
                                print(f"Skipped {patient_name}: SpO2 {spo2} out of range (70-100)")
                        else:
                            print(f"Skipped row: Missing name or SpO2 data")
                            
                    except (ValueError, KeyError) as e:
                        print(f"Error processing row: {e}")
                        continue
                        
                if imported_count > 0:
                    messagebox.showinfo("Import Success", 
                        f"Successfully imported {imported_count} patients from {os.path.basename(file_path)}")
                else:
                    messagebox.showwarning("Import Warning", 
                        f"No valid patient records found in {os.path.basename(file_path)}\n"
                        f"Ensure your CSV has columns for patient names and SpO2 values.")
                
                self.create_main_menu()  # Refresh display
                
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to import patients: {str(e)}")

    def export_alerts_to_csv(self):
        """
        Export alerts to CSV format
        OUTPUT FORMAT: patient_name,alert_type,date,notes
        Includes overwrite protection and user confirmation
        """
        if not self.alerts:
            messagebox.showwarning("No Data", "No alerts to export")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Export Alerts to CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
            
        # Check if file exists and confirm overwrite
        if os.path.exists(file_path):
            if not messagebox.askyesno("File Exists", 
                f"File {os.path.basename(file_path)} already exists. Overwrite?"):
                return
        
        try:
            with open(file_path, 'w', newline='') as csvfile:
                fieldnames = ['patient_name', 'alert_type', 'date', 'notes']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for alert in self.alerts:
                    writer.writerow({
                        'patient_name': alert.patient_name,
                        'alert_type': alert.alert_type,
                        'date': alert.timestamp,
                        'notes': alert.notes
                    })
                
                messagebox.showinfo("Export Success", 
                    f"Successfully exported {len(self.alerts)} alerts to {file_path}")
                    
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export alerts: {str(e)}")

    def export_alerts_to_xml(self):
        """
        Export alerts to XML format
        OUTPUT STRUCTURE:
        <alerts>
            <alert patient="name" type="type" timestamp="timestamp">
                <notes>alert notes</notes>
            </alert>
        </alerts>
        Includes overwrite protection and user confirmation
        """
        if not self.alerts:
            messagebox.showwarning("No Data", "No alerts to export")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Export Alerts to XML",
            defaultextension=".xml",
            filetypes=[("XML files", "*.xml"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
            
        # Check if file exists and confirm overwrite
        if os.path.exists(file_path):
            if not messagebox.askyesno("File Exists", 
                f"File {os.path.basename(file_path)} already exists. Overwrite?"):
                return
        
        try:
            # Create XML structure
            root = ET.Element("alerts")
            
            for alert in self.alerts:
                alert_elem = ET.SubElement(root, "alert")
                alert_elem.set("patient", alert.patient_name)
                alert_elem.set("type", alert.alert_type)
                alert_elem.set("timestamp", alert.timestamp)
                
                notes_elem = ET.SubElement(alert_elem, "notes")
                notes_elem.text = alert.notes
            
            # Write to file with proper formatting
            tree = ET.ElementTree(root)
            tree.write(file_path, encoding='utf-8', xml_declaration=True)
            
            messagebox.showinfo("Export Success", 
                f"Successfully exported {len(self.alerts)} alerts to {file_path}")
                
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export alerts: {str(e)}")

    def create_main_menu(self):
        # Create main menu interface
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()

        # Title
        title = tk.Label(self.root, text="Automated Heart Monitoring Control System",
                        font=("Segoe UI", 20, "bold"))
        title.pack(pady=20)

        # Menu Frame
        menu_frame = ttk.Frame(self.root)
        menu_frame.pack(pady=30)

        # File Operations Frame
        file_frame = ttk.LabelFrame(menu_frame, text="File Operations")
        file_frame.grid(row=0, column=0, columnspan=2, pady=10, padx=10, sticky="ew")

        ttk.Button(file_frame, text="Import Patients from CSV",
                  command=self.import_patients_from_csv, width=25).pack(pady=5)
        ttk.Button(file_frame, text="Export Alerts to CSV",
                  command=self.export_alerts_to_csv, width=25).pack(pady=5)
        ttk.Button(file_frame, text="Export Alerts to XML",
                  command=self.export_alerts_to_xml, width=25).pack(pady=5)

        ttk.Label(menu_frame, text="Management Options:",
                 font=("Segoe UI", 14)).grid(row=1, column=0, columnspan=2, pady=20)

        # Menu Buttons
        ttk.Button(menu_frame, text="Heart Rate Data Management",
                  command=self.heart_rate_management, width=30).grid(row=2, column=0, padx=10, pady=10)
        
        ttk.Button(menu_frame, text="SpO₂ Data Management",
                  command=self.spo2_management, width=30).grid(row=2, column=1, padx=10, pady=10)
        
        ttk.Button(menu_frame, text="Alert Log Management",
                  command=self.alert_management, width=30).grid(row=3, column=0, padx=10, pady=10)
        
        ttk.Button(menu_frame, text="Start Real-time Simulation",
                  command=self.start_simulation, width=30).grid(row=3, column=1, padx=10, pady=10)
        
        
    def heart_rate_management(self):
        # Heart rate data management interface
        for widget in self.root.winfo_children():
            widget.destroy()

        # Create title for heart rate management screen
        title = tk.Label(self.root, text="Heart Rate Data Management",
                        font=("Segoe UI", 18, "bold"))
        title.pack(pady=10)

        # Input Frame for adding new heart rate monitors
        input_frame = ttk.LabelFrame(self.root, text="Add New Patient Monitor")
        input_frame.pack(fill="x", padx=15, pady=10)

        # Create input labels for patient data entry
        ttk.Label(input_frame, text="Patient Name:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Label(input_frame, text="Current Heart Rate:").grid(row=1, column=0, padx=5, pady=5)
        ttk.Label(input_frame, text="Max Safe Heart Rate:").grid(row=2, column=0, padx=5, pady=5)

        # Create input fields for user data entry
        name_entry = ttk.Entry(input_frame, width=20)
        hr_entry = ttk.Entry(input_frame, width=20)
        max_entry = ttk.Entry(input_frame, width=20)

        # Position input fields in grid layout
        name_entry.grid(row=0, column=1, padx=5, pady=5)
        hr_entry.grid(row=1, column=1, padx=5, pady=5)
        max_entry.grid(row=2, column=1, padx=5, pady=5)

        def add_monitor():
            # Validates input and adds new heart monitor with comprehensive error checking
            try:
                # Get user input from entry fields
                name = name_entry.get().strip()
                hr_str = hr_entry.get().strip()
                max_hr_str = max_entry.get().strip()
                
                # Input validation with reasonableness checks
                if not name:
                    messagebox.showerror("Validation Error", "Patient name cannot be empty.")
                    return
                
                if not hr_str or not max_hr_str:
                    messagebox.showerror("Validation Error", "Heart rate fields cannot be empty.")
                    return
                
                try:
                    # Convert string inputs to integers
                    hr = int(hr_str)
                    max_hr = int(max_hr_str)
                except ValueError:
                    messagebox.showerror("Validation Error", "Heart rates must be whole numbers.")
                    return
                
                # Reasonableness validation for physiological ranges
                if hr < 30 or hr > 200:
                    messagebox.showerror("Validation Error", "Current heart rate must be between 30-200 bpm.")
                    return
                
                if max_hr < 50 or max_hr > 220:
                    messagebox.showerror("Validation Error", "Maximum safe heart rate must be between 50-220 bpm.")
                    return
                
                if max_hr <= hr:
                    messagebox.showerror("Validation Error", "Maximum safe heart rate must be greater than current heart rate.")
                    return
                
                # Create and add monitor to system
                monitor = HeartMonitor(name, hr, max_hr)
                self.heart_monitors.append(monitor)
                update_display()
                
                # Clear input fields for next entry
                name_entry.delete(0, tk.END)
                hr_entry.delete(0, tk.END)
                max_entry.delete(0, tk.END)
                
                messagebox.showinfo("Success", f"Heart monitor added for {name}")
                
            except Exception as e:
                messagebox.showerror("Unexpected Error", f"An error occurred: {str(e)}")

        ttk.Button(input_frame, text="Add Monitor", command=add_monitor).grid(row=3, column=0, columnspan=2, pady=10)

        # Display Frame
        display_frame = ttk.LabelFrame(self.root, text="Current Monitors")
        display_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("Patient", "Current HR", "Max Safe HR", "Status")
        tree = ttk.Treeview(display_frame, columns=columns, show="headings", height=10)
        tree.pack(fill="both", expand=True, padx=5, pady=5)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=150)

        def update_display():
            tree.delete(*tree.get_children())
            for monitor in self.heart_monitors:
                tree.insert("", "end", values=(
                    monitor.patient_name,
                    f"{monitor.current_hr} bpm",
                    f"{monitor.max_safe_hr} bpm",
                    monitor.status
                ))

        ttk.Button(self.root, text="Back to Main Menu", 
                  command=self.create_main_menu).pack(pady=10)

        update_display()

    def spo2_management(self):
        """SpO₂ sensor management interface"""
        for widget in self.root.winfo_children():
            widget.destroy()

        title = tk.Label(self.root, text="SpO₂ Sensor Management",
                        font=("Segoe UI", 18, "bold"))
        title.pack(pady=10)

        # Input Frame
        input_frame = ttk.LabelFrame(self.root, text="Add New SpO₂ Sensor")
        input_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(input_frame, text="Patient Name:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Label(input_frame, text="Current SpO₂ (%):").grid(row=1, column=0, padx=5, pady=5)

        name_entry = ttk.Entry(input_frame, width=20)
        spo2_entry = ttk.Entry(input_frame, width=20)

        name_entry.grid(row=0, column=1, padx=5, pady=5)
        spo2_entry.grid(row=1, column=1, padx=5, pady=5)

        def add_sensor():
            """Validates input and adds new SpO₂ sensor with comprehensive error checking."""
            try:
                name = name_entry.get().strip()
                spo2_str = spo2_entry.get().strip()
                
                # Input validation with reasonableness checks
                if not name:
                    messagebox.showerror("Validation Error", "Patient name cannot be empty.")
                    return
                
                if not spo2_str:
                    messagebox.showerror("Validation Error", "SpO₂ field cannot be empty.")
                    return
                
                try:
                    spo2 = int(spo2_str)
                except ValueError:
                    messagebox.showerror("Validation Error", "SpO₂ must be a whole number.")
                    return
                
                # Reasonableness validation for physiological ranges
                if spo2 < 70 or spo2 > 100:
                    messagebox.showerror("Validation Error", "SpO₂ must be between 70-100% (normal clinical range).")
                    return
                
                # Create and add sensor
                sensor = SpO2Sensor(name, spo2)
                self.spo2_sensors.append(sensor)
                update_display()
                
                # Clear input fields
                name_entry.delete(0, tk.END)
                spo2_entry.delete(0, tk.END)
                
                messagebox.showinfo("Success", f"SpO₂ sensor added for {name}")
                
            except Exception as e:
                messagebox.showerror("Unexpected Error", f"An error occurred: {str(e)}")

        ttk.Button(input_frame, text="Add Sensor", command=add_sensor).grid(row=2, column=0, columnspan=2, pady=10)

        # Display Frame
        display_frame = ttk.LabelFrame(self.root, text="Current Sensors")
        display_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("Patient", "SpO₂", "Status", "Last Updated", "Active")
        tree = ttk.Treeview(display_frame, columns=columns, show="headings", height=10)
        tree.pack(fill="both", expand=True, padx=5, pady=5)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=120)

        def update_display():
            tree.delete(*tree.get_children())
            for sensor in self.spo2_sensors:
                tree.insert("", "end", values=(
                    sensor.patient_name,
                    f"{sensor.current_spo2}%",
                    sensor.status,
                    sensor.last_updated,
                    "Yes" if sensor.active else "No"
                ))

        ttk.Button(self.root, text="Back to Main Menu", 
                  command=self.create_main_menu).pack(pady=10)

        update_display()

    def alert_management(self):
        """Alert notification management interface"""
        for widget in self.root.winfo_children():
            widget.destroy()

        title = tk.Label(self.root, text="Alert Notification Management",
                        font=("Segoe UI", 18, "bold"))
        title.pack(pady=10)

        # Display Frame
        display_frame = ttk.LabelFrame(self.root, text="Active Alerts")
        display_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("Patient", "Alert Type", "Timestamp", "Notes", "Status")
        tree = ttk.Treeview(display_frame, columns=columns, show="headings", height=12)
        tree.pack(fill="both", expand=True, padx=5, pady=5)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=150)

        def update_display():
            tree.delete(*tree.get_children())
            for alert in self.alerts:
                tree.insert("", "end", values=(
                    alert.patient_name,
                    alert.alert_type,
                    alert.timestamp,
                    alert.notes,
                    "Resolved" if alert.resolved else "Active"
                ))

        def mark_resolved():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("No Selection", "Please select an alert to resolve")
                return
            
            for item in selected:
                index = tree.index(item)
                if index < len(self.alerts):
                    self.alerts[index].resolved = True
            
            update_display()
            messagebox.showinfo("Success", "Alert(s) marked as resolved")

        ttk.Button(self.root, text="Mark Selected as Resolved", command=mark_resolved).pack(pady=5)
        ttk.Button(self.root, text="Back to Main Menu", 
                  command=self.create_main_menu).pack(pady=10)

        update_display()

    def start_simulation(self):
        """Start real-time simulation of all monitors and sensors"""
        for widget in self.root.winfo_children():
            widget.destroy()

        title = tk.Label(self.root, text="Real-time Monitoring Simulation",
                        font=("Segoe UI", 18, "bold"))
        title.pack(pady=10)

        # Simulation Frame
        sim_frame = ttk.Frame(self.root)
        sim_frame.pack(fill="both", expand=True, padx=15, pady=10)

        # Heart Rate Display
        hr_frame = ttk.LabelFrame(sim_frame, text="Heart Rate Monitors")
        hr_frame.pack(side="left", fill="both", expand=True, padx=5)

        hr_columns = ("Patient", "Heart Rate", "Status")
        hr_tree = ttk.Treeview(hr_frame, columns=hr_columns, show="headings", height=8)
        hr_tree.pack(fill="both", expand=True, padx=5, pady=5)

        for col in hr_columns:
            hr_tree.heading(col, text=col)
            hr_tree.column(col, anchor="center", width=120)

        # SpO₂ Display
        spo2_frame = ttk.LabelFrame(sim_frame, text="SpO₂ Sensors")
        spo2_frame.pack(side="right", fill="both", expand=True, padx=5)

        spo2_columns = ("Patient", "SpO₂", "Status")
        spo2_tree = ttk.Treeview(spo2_frame, columns=spo2_columns, show="headings", height=8)
        spo2_tree.pack(fill="both", expand=True, padx=5, pady=5)

        for col in spo2_columns:
            spo2_tree.heading(col, text=col)
            spo2_tree.column(col, anchor="center", width=120)

        # Store tree widgets as instance variables
        self.hr_tree = hr_tree
        self.spo2_tree = spo2_tree
        self.simulation_running = True

        ttk.Button(self.root, text="Stop Simulation & Return to Menu", 
                  command=self.stop_simulation).pack(pady=10)

        # Start simulation with proper method reference
        self.run_simulation()

    def update_simulation(self):
        """Updates simulation display with current monitoring data."""
        if not self.simulation_running or not self.hr_tree or not self.spo2_tree:
            return
            
        # Update heart rate monitors
        self.hr_tree.delete(*self.hr_tree.get_children())
        for monitor in self.heart_monitors:
            old_hr = monitor.current_hr
            new_hr = monitor.simulate_hourly_change()
            
            # Check for alerts
            if monitor.status == "Alert":
                alert = AlertNotification(
                    "High Heart Rate",
                    monitor.patient_name,
                    f"Heart rate increased from {old_hr} to {new_hr} bpm"
                )
                self.alerts.append(alert)
            
            self.hr_tree.insert("", "end", values=(
                monitor.patient_name,
                f"{new_hr} bpm",
                monitor.status
            ))

        # Update SpO₂ sensors
        self.spo2_tree.delete(*self.spo2_tree.get_children())
        for sensor in self.spo2_sensors:
            old_spo2 = sensor.current_spo2
            new_spo2 = sensor.simulate_reading()
            
            # Check for alerts
            if sensor.status in ["Low", "Critical"]:
                alert = AlertNotification(
                    "Low SpO₂",
                    sensor.patient_name,
                    f"SpO₂ dropped from {old_spo2}% to {new_spo2}%"
                )
                self.alerts.append(alert)
            
            self.spo2_tree.insert("", "end", values=(
                sensor.patient_name,
                f"{new_spo2}%",
                sensor.status
            ))

    def stop_simulation(self):
        """Stops simulation and returns to main menu"""
        self.simulation_running = False
        self.hr_tree = None
        self.spo2_tree = None
        self.create_main_menu()

    def run_simulation(self):
        """Starts the real-time simulation loop."""
        if self.simulation_running:
            self.update_simulation()
            # Schedule next update in 2 seconds
            self.root.after(2000, self.run_simulation)


if __name__ == "__main__":
    root = tk.Tk()
    app = AutomatedHeartMonitoringSystem(root)
    root.mainloop()
