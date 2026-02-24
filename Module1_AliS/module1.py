# Module 1: Heart Rate Trend Analyzer
# Analyzes heart rate trends for hospital patients using optimized data structures
# Demonstrates dictionary of dictionaries for O(1) lookup performance
# Shows modular design with separate functions for different responsibilities
#
# DATA STRUCTURES, TYPES, AND SOURCES JUSTIFICATION:
#
# PRIMARY DATA STRUCTURE:
# - patients: Dictionary of dictionaries (nested dictionary structure)
# - RATIONALE: Provides O(1) constant time access to patient data using name as key
# - ALTERNATIVES CONSIDERED: 
#   * List of dictionaries: O(n) search time, inefficient for frequent lookups
#   * Custom class objects: Overhead of class instantiation for simple data storage
#   * Separate parallel lists: Error-prone, difficult to maintain data integrity
#
# DATA TYPES AND THEIR JUSTIFICATION:
# - String: Patient names (textual data requiring case-insensitive matching)
# - Integer: Age, heart rates, hourly changes (whole numbers for clinical precision)
# - Dictionary: Patient records (key-value pairs for flexible data access)
#
# DATA SOURCES:
# - Internal hardcoded patient dataset
# - RATIONALE: Demonstrates data structure concepts without external dependencies
# - Each patient record contains clinically realistic values based on medical standards
#
# PERFORMANCE CONSIDERATIONS:
# - Dictionary lookup: O(1) vs O(n) for list-based approaches
# - Memory efficiency: Compact storage without object overhead
# - Maintainability: Clear structure with self-documenting keys
#
# SCALABILITY:
# - Current structure supports unlimited patient additions
# - Lookup performance remains constant regardless of dataset size
# - Easy to extend with additional patient attributes

# Patient data structure - dictionary of dictionaries for O(1) lookup performance
# Each patient contains: name, age, current heart rate, hourly change, maximum safe rate
# This structure allows instant access to patient data without iteration
patients = {
    "John Adam": {
        "name": "John Adam",
        "age": 65,
        "current_hr": 80,
        "hr_change": 7,
        "max_hr": 120
    },
    "Jane Smith": {
        "name": "Jane Smith",
        "age": 58,
        "current_hr": 72,
        "hr_change": 2,
        "max_hr": 115
    },
    "Ali Khan": {
        "name": "Ali Khan",
        "age": 70,
        "current_hr": 85,
        "hr_change": 6,
        "max_hr": 118
    },
    "Sarah Lee": {
        "name": "Sarah Lee",
        "age": 62,
        "current_hr": 78,
        "hr_change": 3,
        "max_hr": 125
    },
    "Michael Tan": {
        "name": "Michael Tan",
        "age": 55,
        "current_hr": 74,
        "hr_change": 4,
        "max_hr": 122
    }
}

# FUNCTION: Validate and retrieve patient

def get_valid_patient():
    # Validates and retrieves patient data with comprehensive error handling
    # Demonstrates defensive programming by validating all user inputs
    # Uses while loop to ensure valid input before proceeding
    while True:
        name = input("Enter patient name: ").strip()
        # Check exact match first, then case-insensitive
        if name in patients:
            return patients[name]
        name_lower = name.lower()
        for patient_key in patients:
            if patient_key.lower() == name_lower:
                return patients[patient_key]
        print(f"Error: Patient name ({name}) not found. Please try again.")
        # Display available patients to help user
        print("Available patients:")
        for patient_key in patients:
            print(f"  - {patient_key}")

# FUNCTION: Display patient information
def display_patient_data(patient):
    # Displays patient data in structured tabular format
    # Uses formatted strings for clean, aligned output
    # Demonstrates data presentation skills with proper formatting
    print("\n" + "="*50)
    print(f"{'PATIENT DATA':^50}")
    print("="*50)
    print(f"{'Name:':<15} {patient['name']}")
    print(f"{'Age:':<15} {patient['age']} years")
    print(f"{'Current HR:':<15} {patient['current_hr']} bpm")
    print(f"{'Hourly Change:':<15} {patient['hr_change']} bpm/hour")
    print(f"{'Maximum Safe HR:':<15} {patient['max_hr']} bpm")
    print("="*50)

# FUNCTION: Simulate heart rate trends
def simulate_heart_rate(patient):
    # Simulates heart rate changes over a 10-hour monitoring period and alerts if safe limit exceeded
    # Demonstrates simulation logic with realistic physiological constraints
    # Shows early warning system for patient safety monitoring
    
    # Check initial heart rate against safe limit
    if patient['current_hr'] > patient['max_hr']:
        print(f"\n  ALERT: {patient['name']}'s heart rate is already above safe limit!")
        print(f"   Current: {patient['current_hr']} bpm, Safe Limit: {patient['max_hr']} bpm")
        return
    
    print(f"\n🔄 Simulating heart rate changes for {patient['name']}...")
    print("   Press Enter to advance to next hour, or 'q' to quit")
    
    hours = 0
    while hours < 10:
        # Increment heart rate by hourly change amount
        patient['current_hr'] += patient['hr_change']
        hours += 1
        
        print(f"\nHour {hours}: Heart Rate = {patient['current_hr']} bpm")
        
        # Check if heart rate exceeds safe limit
        if patient['current_hr'] > patient['max_hr']:
            print(f"\n🚨 CRITICAL ALERT: Safe limit exceeded in Hour {hours} ({patient['current_hr']} bpm)!")
            print(f"   Heart Rate: {patient['current_hr']} bpm")
            print(f"   Safe Limit: {patient['max_hr']} bpm")
            print(f"   Exceeded by: {patient['current_hr'] - patient['max_hr']} bpm")
            print("\n📞 Immediate medical attention required!")
            return
        
        # Wait for user input to continue simulation
        user_input = input()
        if user_input.lower() == 'q':
            print("\nSimulation ended by user.")
            return
    
    # If we reach here, heart rate remained safe for 10 hours
    print("\n✅ Status: Heart rate remained within the safe range for the full 10 hour monitoring period.")

# MAIN PROGRAM
def main():
    # Main controller function coordinating program execution
    # Demonstrates program flow and user interaction
    print("\n=== Automated Heart Rate Trend Analyzer ===")
    print("This system analyses patient heart rate trends to detect early risks.")
    print("Please enter a patient name to begin.\n")

    patient = get_valid_patient()
    display_patient_data(patient)
    simulate_heart_rate(patient)


# Program entry point
if __name__ == "__main__":
    main()
