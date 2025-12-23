import csv
import datetime
import os

class CloudBackup:
    def __init__(self):
        self.backup_folder = "cloud_backups"
        if not os.path.exists(self.backup_folder):
            os.makedirs(self.backup_folder)
    
    def backup_today(self, db):
        """Backup today's data"""
        try:
            today = datetime.date.today().isoformat()
            
            # Backup students
            students = db.get_all_students()
            student_file = f"{self.backup_folder}/students_{today}.csv"
            
            with open(student_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['ID', 'Name', 'Email', 'Phone', 'Course', 'Department'])
                
                for student in students:
                    writer.writerow([
                        student.get('student_id', ''),
                        student.get('name', ''),
                        student.get('email', ''),
                        student.get('phone', ''),
                        student.get('course', ''),
                        student.get('department', '')
                    ])
            
            print(f"✅ Backup created: {student_file}")
            return True
            
        except Exception as e:
            print(f"❌ Backup failed: {e}")
            return False