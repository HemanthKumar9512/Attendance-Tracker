"""
Simple CLI Attendance System
Main application file
"""

import sys
import datetime
from database import Database

class AttendanceSystem:
    def __init__(self):
        """Initialize the attendance system"""
        self.db = Database()
        self.current_date = datetime.date.today().isoformat()
    
    def display_menu(self):
        """Display main menu"""
        print("\n" + "="*50)
        print("      ATTENDANCE MANAGEMENT SYSTEM")
        print("="*50)
        print("1. Register New Student")
        print("2. Mark Attendance")
        print("3. View Today's Attendance")
        print("4. View All Students")
        print("5. View Student Attendance")
        print("6. Update Student Information")
        print("7. Delete Student")
        print("8. Export Attendance to CSV")
        print("9. View Attendance Summary")
        print("0. Exit")
        print("-"*50)
    
    def register_student(self):
        """Register a new student"""
        print("\n--- REGISTER NEW STUDENT ---")
        
        name = input("Enter student name: ").strip()
        student_id = input("Enter student ID: ").strip()
        email = input("Enter email (optional): ").strip()
        phone = input("Enter phone (optional): ").strip()
        course = input("Enter course (optional): ").strip()
        year = input("Enter year (optional): ").strip()
        
        if not name or not student_id:
            print("❌ Name and Student ID are required!")
            return
        
        if self.db.add_student(name, student_id, email, phone, course, year):
            print(f"✅ Student {name} registered successfully!")
        else:
            print("❌ Failed to register student")
    
    def mark_attendance(self):
        """Mark attendance for students"""
        print("\n--- MARK ATTENDANCE ---")
        
        print("1. Mark by Student ID")
        print("2. Mark all students present")
        print("3. Mark as Absent")
        print("4. Mark as Late")
        choice = input("Choose option (1-4): ").strip()
        
        if choice == "1":
            student_id = input("Enter Student ID: ").strip()
            status = "Present"
            
            # Check if student exists
            student = self.db.get_student_by_id(student_id)
            if not student:
                print(f"❌ Student ID {student_id} not found!")
                return
            
            if self.db.mark_attendance(student_id, status):
                print(f"✅ Attendance marked for {student[1]} ({student_id})")
            else:
                print("❌ Failed to mark attendance")
        
        elif choice == "2":
            # Mark all students present
            students = self.db.get_all_students()
            if not students:
                print("❌ No students registered yet")
                return
            
            count = 0
            for student in students:
                student_id = student[2]
                if self.db.mark_attendance(student_id, "Present", "Manual"):
                    count += 1
            
            print(f"✅ Marked {count} students as present")
        
        elif choice == "3":
            student_id = input("Enter Student ID: ").strip()
            if self.db.mark_attendance(student_id, "Absent"):
                print(f"✅ Marked {student_id} as absent")
        
        elif choice == "4":
            student_id = input("Enter Student ID: ").strip()
            if self.db.mark_attendance(student_id, "Late"):
                print(f"✅ Marked {student_id} as late")
        
        else:
            print("❌ Invalid choice")
    
    def view_today_attendance(self):
        """View today's attendance"""
        print("\n--- TODAY'S ATTENDANCE ---")
        print(f"Date: {self.current_date}")
        print("-"*70)
        
        records = self.db.get_today_attendance()
        
        if not records:
            print("No attendance records for today")
            return
        
        print(f"{'Time':<10} {'Student ID':<12} {'Name':<20} {'Status':<10} {'Method':<10}")
        print("-"*70)
        
        for record in records:
            time, student_id, name, status, method, course = record
            print(f"{time:<10} {student_id:<12} {name:<20} {status:<10} {method:<10}")
        
        print("-"*70)
        print(f"Total records: {len(records)}")
    
    def view_all_students(self):
        """View all registered students"""
        print("\n--- ALL REGISTERED STUDENTS ---")
        print("-"*80)
        
        students = self.db.get_all_students()
        
        if not students:
            print("No students registered yet")
            return
        
        print(f"{'ID':<3} {'Student ID':<12} {'Name':<20} {'Course':<20} {'Year':<5}")
        print("-"*80)
        
        for student in students:
            student_id = student[0]
            student_code = student[2]
            name = student[1]
            course = student[5] or "N/A"
            year = student[6] or "N/A"
            print(f"{student_id:<3} {student_code:<12} {name:<20} {course:<20} {year:<5}")
        
        print("-"*80)
        print(f"Total students: {len(students)}")
    
    def view_student_attendance(self):
        """View attendance for a specific student"""
        print("\n--- STUDENT ATTENDANCE ---")
        
        student_id = input("Enter Student ID: ").strip()
        
        # Check if student exists
        student = self.db.get_student_by_id(student_id)
        if not student:
            print(f"❌ Student ID {student_id} not found!")
            return
        
        start_date = input("Enter start date (YYYY-MM-DD, optional): ").strip()
        end_date = input("Enter end date (YYYY-MM-DD, optional): ").strip()
        
        records = self.db.get_student_attendance(student_id, start_date, end_date)
        
        print(f"\nAttendance for: {student[1]} ({student_id})")
        print("-"*50)
        
        if not records:
            print("No attendance records found")
            return
        
        present_count = sum(1 for r in records if r[2] == "Present")
        absent_count = sum(1 for r in records if r[2] == "Absent")
        late_count = sum(1 for r in records if r[2] == "Late")
        total = len(records)
        
        print(f"{'Date':<12} {'Time':<10} {'Status':<10} {'Method':<10}")
        print("-"*50)
        
        for record in records:
            date, time, status, method = record
            print(f"{date:<12} {time:<10} {status:<10} {method:<10}")
        
        print("-"*50)
        print(f"Total: {total} | Present: {present_count} | Absent: {absent_count} | Late: {late_count}")
        
        if total > 0:
            attendance_rate = (present_count / total) * 100
            print(f"Attendance Rate: {attendance_rate:.1f}%")
    
    def update_student(self):
        """Update student information"""
        print("\n--- UPDATE STUDENT INFORMATION ---")
        
        student_id = input("Enter Student ID to update: ").strip()
        
        # Check if student exists
        student = self.db.get_student_by_id(student_id)
        if not student:
            print(f"❌ Student ID {student_id} not found!")
            return
        
        print(f"\nCurrent information for {student[1]}:")
        print(f"Name: {student[1]}")
        print(f"Email: {student[3]}")
        print(f"Phone: {student[4]}")
        print(f"Course: {student[5]}")
        print(f"Year: {student[6]}")
        print("\nLeave blank to keep current value")
        
        name = input(f"New name [{student[1]}]: ").strip()
        email = input(f"New email [{student[3] or ''}]: ").strip()
        phone = input(f"New phone [{student[4] or ''}]: ").strip()
        course = input(f"New course [{student[5] or ''}]: ").strip()
        year = input(f"New year [{student[6] or ''}]: ").strip()
        
        # Use empty strings for blank inputs
        name = name if name else None
        email = email if email else None
        phone = phone if phone else None
        course = course if course else None
        year = year if year else None
        
        if self.db.update_student(student_id, name, email, phone, course, year):
            print("✅ Student information updated successfully!")
        else:
            print("❌ Failed to update student information")
    
    def delete_student(self):
        """Delete a student"""
        print("\n--- DELETE STUDENT ---")
        
        student_id = input("Enter Student ID to delete: ").strip()
        
        # Check if student exists
        student = self.db.get_student_by_id(student_id)
        if not student:
            print(f"❌ Student ID {student_id} not found!")
            return
        
        confirm = input(f"Are you sure you want to delete {student[1]} ({student_id})? (yes/no): ").strip().lower()
        
        if confirm == "yes":
            if self.db.delete_student(student_id):
                print(f"✅ Student {student[1]} deleted successfully!")
            else:
                print("❌ Failed to delete student")
        else:
            print("⚠️ Deletion cancelled")
    
    def export_to_csv(self):
        """Export attendance to CSV"""
        print("\n--- EXPORT ATTENDANCE TO CSV ---")
        
        date = input("Enter date (YYYY-MM-DD, leave blank for today): ").strip()
        if not date:
            date = self.current_date
        
        filename = input(f"Enter filename [attendance_{date}.csv]: ").strip()
        if not filename:
            filename = f"attendance_{date}.csv"
        
        if self.db.export_attendance_to_csv(date, filename):
            print(f"✅ Attendance exported to {filename}")
        else:
            print("❌ Failed to export attendance")
    
    def view_summary(self):
        """View attendance summary"""
        print("\n--- ATTENDANCE SUMMARY ---")
        
        date = input("Enter date (YYYY-MM-DD, leave blank for today): ").strip()
        
        summary = self.db.get_attendance_summary(date)
        
        print(f"\nDate: {summary['date']}")
        print("-"*40)
        print(f"Total Students: {summary['total_students']}")
        print(f"Present: {summary['present']}")
        print(f"Absent: {summary['absent']}")
        print(f"Late: {summary['late']}")
        print(f"Attendance Rate: {summary['attendance_rate']:.1f}%")
        print("-"*40)
    
    def run(self):
        """Main application loop"""
        print("="*50)
        print("      ATTENDANCE SYSTEM v1.0")
        print("="*50)
        print("Starting system...")
        
        while True:
            self.display_menu()
            
            try:
                choice = input("\nEnter your choice (0-9): ").strip()
                
                if choice == "0":
                    print("\nThank you for using Attendance System!")
                    print("Goodbye! 👋")
                    break
                
                elif choice == "1":
                    self.register_student()
                
                elif choice == "2":
                    self.mark_attendance()
                
                elif choice == "3":
                    self.view_today_attendance()
                
                elif choice == "4":
                    self.view_all_students()
                
                elif choice == "5":
                    self.view_student_attendance()
                
                elif choice == "6":
                    self.update_student()
                
                elif choice == "7":
                    self.delete_student()
                
                elif choice == "8":
                    self.export_to_csv()
                
                elif choice == "9":
                    self.view_summary()
                
                else:
                    print("❌ Invalid choice! Please try again.")
            
            except KeyboardInterrupt:
                print("\n\n⚠️  Operation cancelled by user")
                continue
            
            except Exception as e:
                print(f"❌ An error occurred: {e}")
                continue
            
            # Pause after each operation
            input("\nPress Enter to continue...")

# Main entry point
if __name__ == "__main__":
    try:
        app = AttendanceSystem()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        input("Press Enter to exit...")