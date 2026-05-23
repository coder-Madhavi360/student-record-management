import csv
import os

STUDENT_FILE = "student_records.csv"
DELETED_FILE = "deleted_records.csv"
IMPORT_ERROR_FILE = "import_errors.csv"

FIELDS = [
    "Roll_No", "Name", "Branch", "Year", "Gender", "Age", "Attendance_%",
    "Mid1_Marks", "Mid2_Marks", "Quiz_Marks", "Final_Marks",
    "Total_Marks", "Grade"
]

def load_students():
    if not os.path.exists(STUDENT_FILE):
        with open(STUDENT_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
    with open(STUDENT_FILE, "r") as f:
        return list(csv.DictReader(f))

def save_students(students):
    with open(STUDENT_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(students)

def calculate_total_and_grade(student):
    try:
        mid1 = float(student.get("Mid1_Marks", 0) or 0)
        mid2 = float(student.get("Mid2_Marks", 0) or 0)
        quiz = float(student.get("Quiz_Marks", 0) or 0)
        final = float(student.get("Final_Marks", 0) or 0)
        total = mid1 + mid2 + quiz + final
    except ValueError:
        total = 0

    student["Total_Marks"] = str(total)

    
    if total >= 90:
        grade = "A"
    elif total >= 75:
        grade = "B"
    elif total >= 60:
        grade = "C"
    elif total >= 40:
        grade = "D"
    else:
        grade = "F"
    student["Grade"] = grade
    return student

def input_student():
    student = {}
    for field in FIELDS:
        if field in ["Total_Marks", "Grade"]:
            continue  # auto-calculated

        while True:
            val = input(f"Enter {field}: ")

            if field == "Roll_No":
                if not val.isdigit():
                    print("Roll_No must be an integer.")
                    continue
            elif field == "Attendance_%":
                try:
                    num = float(val)
                    if not (0 <= num <= 100):
                        print("Attendance must be between 0 and 100.")
                        continue
                except ValueError:
                    print("Attendance must be a number.")
                    continue
            elif field in ["Mid1_Marks", "Mid2_Marks", "Quiz_Marks", "Final_Marks"]:
                try:
                    num = float(val)
                    if num < 0:
                        print("Marks cannot be negative.")
                        continue
                except ValueError:
                    print("Marks must be a number.")
                    continue
            elif field == "Age":
                if not val.isdigit() or int(val) <= 0:
                    print("Age must be a positive integer.")
                    continue
            break

        student[field] = val

    student = calculate_total_and_grade(student)
    return student

def add_student():
    students = load_students()
    new_student = input_student()
    for s in students:
        if s["Roll_No"] == new_student["Roll_No"]:
            print("Duplicate Roll_No found! Cannot add student.")
            return
    students.append(new_student)
    save_students(students)
    print("Student added successfully!")

def search_student():
    students = load_students()
    key = input("Search by Roll_No or Name: ")
    found = [s for s in students if s["Roll_No"] == key or key.lower() in s["Name"].lower()]
    if found:
        for s in found:
            print(s)
    else:
        print("No matching student found.")

def update_student():
    students = load_students()
    roll = input("Enter Roll_No of student to update: ")
    for s in students:
        if s["Roll_No"] == roll:
            print("Current Data:", s)
            print("Enter new details (leave blank to keep old value):")
            for field in FIELDS:
                if field in ["Total_Marks", "Grade"]:
                    continue
                while True:
                    val = input(f"{field} [{s[field]}]: ")
                    if not val:
                        break
                    if field == "Roll_No":
                        if not val.isdigit():
                            print("Roll_No must be an integer.")
                            continue
                    elif field == "Attendance_%":
                        try:
                            num = float(val)
                            if not (0 <= num <= 100):
                                print("Attendance must be between 0 and 100.")
                                continue
                        except ValueError:
                            print("Attendance must be a number.")
                            continue
                    elif field in ["Mid1_Marks", "Mid2_Marks", "Quiz_Marks", "Final_Marks"]:
                        try:
                            num = float(val)
                            if num < 0:
                                print(" Marks cannot be negative.")
                                continue
                        except ValueError:
                            print("Marks must be a number.")
                            continue
                    elif field == "Age":
                        if not val.isdigit() or int(val) <= 0:
                            print("Age must be a positive integer.")
                            continue
                    break
                if val:
                    s[field] = val
            s = calculate_total_and_grade(s)
            save_students(students)
            print(" Record updated successfully!")
            return
    print("Student not found!")

def delete_student():
    students = load_students()
    roll = input("Enter Roll_No of student to delete: ")
    for s in students:
        if s["Roll_No"] == roll:
            confirm = input("Are you sure? (Y/N): ")
            if confirm.lower() == "y":
                students.remove(s)
     
                save_students(students)
                with open(DELETED_FILE, "a", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=FIELDS)
                    if f.tell() == 0:
                        writer.writeheader()
                    writer.writerow(s)
                print("Student deleted and archived.")
            return
    print("Student not found!")

def report_summary():
    students = load_students()
    if not students:
        print("No records found!")
        return

    total = len(students)
    marks = [float(s["Total_Marks"]) for s in students if s["Total_Marks"].replace('.','',1).isdigit()]
    if not marks:
        print("No marks available to calculate summary.")
        return

    avg = sum(marks) / len(marks)

    highest = max(students, key=lambda s: float(s["Total_Marks"] or 0))
    lowest = min(students, key=lambda s: float(s["Total_Marks"] or 0))

    grade_counts = {"A":0, "B":0, "C":0, "D":0, "F":0}
    for s in students:
        grade_counts[s["Grade"]] += 1

    print(f"Total Students: {total}")
    print(f"Class Average: {avg:.2f}")
    print(f" Topper: {highest['Name']} ({highest['Total_Marks']})")
    print(f"Lowest: {lowest['Name']} ({lowest['Total_Marks']})")
    print(" Grade Distribution:", grade_counts)

    branch = input("Enter branch for report export: ")
    year = input("Enter year for report export: ")
    report_file = f"report_{branch}_{year}.csv"
    with open(report_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(students)
    print(f"Report exported to {report_file}")

def sort_filter():
    students = load_students()
    key = input("Sort/Filter by (Attendance_%/Total_Marks): ")
    try:
        students.sort(key=lambda s: float(s[key] or 0), reverse=True)
        for s in students:
            print(s)
        export = input("Export sorted data to CSV? (Y/N): ")
        if export.lower() == "y":
            filename = f"sorted_{key}.csv"
            with open(filename, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(students)
            print(f"Sorted data exported to {filename}")
    except Exception:
        print("Invalid key!")

def bulk_import():
    filename = input("Enter CSV filename to import: ")
    if not os.path.exists(filename):
        print("File not found!")
        return

    students = load_students()
    existing_rolls = {s["Roll_No"] for s in students}

    errors = []
    with open(filename, "r") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            try:
                if row["Roll_No"] in existing_rolls:
                    raise ValueError("Duplicate Roll_No")
                try:
                    row["Roll_No"] = str(int(row["Roll_No"]))
                    row["Age"] = str(int(row["Age"]))
                    for mark_field in ["Mid1_Marks", "Mid2_Marks", "Quiz_Marks", "Final_Marks"]:
                        row[mark_field] = str(float(row.get(mark_field, 0) or 0))
                    attendance = float(row.get("Attendance_%", 0) or 0)
                    if not (0 <= attendance <= 100):
                        raise ValueError("Attendance out of range")
                    row["Attendance_%"] = str(attendance)
                except Exception as ve:
                    raise ValueError(f"Validation error: {ve}")

                row = calculate_total_and_grade(row)
                students.append(row)
                existing_rolls.add(row["Roll_No"])
            except Exception as e:
                errors.append({"line": i, "error": str(e), "row": row})

    save_students(students)
    if errors:
        with open(IMPORT_ERROR_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["line","error","row"])
            writer.writeheader()
            writer.writerows(errors)
        print(f"Import completed with {len(errors)} errors. See {IMPORT_ERROR_FILE}")
    else:
        print("Import completed successfully!")

def menu():
    while True:
        print("\n--- Student Management System ---")
        print("1. Add Student")
        print("2. Search Student")
        print("3. Update Student")
        print("4. Delete Student")
        print("5. Report Summary")
        print("6. Sort/Filter Students")
        print("7. Bulk Import Students")
        print("8. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            search_student()
        elif choice == "3":
            update_student()
        elif choice == "4":
            delete_student()
        elif choice == "5":
            report_summary()
        elif choice == "6":
            sort_filter()
        elif choice == "7":
            bulk_import()
        elif choice == "8":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    menu()