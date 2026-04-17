"""
Enhanced Database Module for Attendance System
"""

import sqlite3
import datetime
import csv
import json
import os
import hashlib

class AttendanceDatabase:
    def __init__(self, db_name="attendance.db"):
        """Initialize database connection"""
        self.db_name = db_name
        self.conn = None
        self.init_database()
        self.create_backup_dir()

    def create_backup_dir(self):
        """Create backup directory if it doesn't exist"""
        os.makedirs('backups', exist_ok=True)

    def connect(self):
        """Create database connection"""
        self.conn = sqlite3.connect(self.db_name)
        self.conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return self.conn.cursor()

    def commit_close(self, cursor):
        """Commit changes and close connection"""
        self.conn.commit()
        self.conn.close()

    def hash_password(self, password: str) -> str:
        """Hash a password for secure storage"""
        return hashlib.sha256(password.encode('utf-8')).hexdigest()

    def init_database(self):
        """Create database tables if they don't exist"""
        cursor = self.connect()

        # Create students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                student_id TEXT UNIQUE NOT NULL,
                email TEXT,
                phone TEXT,
                course TEXT,
                year INTEGER,
                department TEXT,
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                face_data BLOB,
                photo_path TEXT
            )
        ''')

        # Create attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                date DATE NOT NULL,
                time TIME NOT NULL,
                status TEXT DEFAULT 'Present',
                check_type TEXT DEFAULT 'Manual',
                late_minutes INTEGER DEFAULT 0,
                notes TEXT,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                UNIQUE(student_id, date)
            )
        ''')

        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('teacher', 'student')),
                student_id TEXT,
                face_image_path TEXT,
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            )
        ''')

        # Create courses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT UNIQUE NOT NULL,
                course_name TEXT NOT NULL,
                department TEXT,
                instructor TEXT
            )
        ''')

        # Create settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')

        # Insert default settings
        default_settings = [
            ('attendance_threshold', '70'),
            ('late_threshold_minutes', '15'),
            ('auto_backup', 'true'),
            ('theme', 'light'),
            ('language', 'en')
        ]

        for key, value in default_settings:
            cursor.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (key, value)
            )

        self.commit_close(cursor)
        print("✅ Database initialized successfully")

    def add_user(self, username, password, role, student_id=None, face_image_path=None):
        """Create a teacher or student user account"""
        cursor = self.connect()
        try:
            cursor.execute('''
                INSERT INTO users (username, password_hash, role, student_id, face_image_path)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                username,
                self.hash_password(password),
                role,
                student_id,
                face_image_path,
            ))
            self.commit_close(cursor)
            return True, "User account created successfully"
        except sqlite3.IntegrityError as e:
            self.conn.close()
            if 'UNIQUE' in str(e).upper():
                return False, f"Username or student ID already exists"
            return False, f"Error: {str(e)}"
        except Exception as e:
            self.conn.close()
            return False, f"Error: {str(e)}"

    def authenticate_user(self, username, password):
        """Authenticate a user by username and password"""
        cursor = self.connect()
        password_hash = self.hash_password(password)
        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password_hash=?",
            (username, password_hash),
        )
        row = cursor.fetchone()
        self.conn.close()
        return dict(row) if row else None

    def get_user(self, username):
        """Get a user account by username"""
        cursor = self.connect()
        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        row = cursor.fetchone()
        self.conn.close()
        return dict(row) if row else None

    def get_user_by_student_id(self, student_id):
        """Get a student user account by student ID"""
        cursor = self.connect()
        cursor.execute("SELECT * FROM users WHERE student_id=?", (student_id,))
        row = cursor.fetchone()
        self.conn.close()
        return dict(row) if row else None

    def get_all_users(self):
        """Get all users from the database"""
        cursor = self.connect()
        cursor.execute("SELECT username, role, student_id, face_image_path FROM users ORDER BY username")
        users = [dict(row) for row in cursor.fetchall()]
        self.conn.close()
        return users

    def delete_user(self, username=None, student_id=None):
        """Delete a user account by username or student ID"""
        cursor = self.connect()
        try:
            if username is not None:
                cursor.execute("DELETE FROM users WHERE username=?", (username,))
            elif student_id is not None:
                cursor.execute("DELETE FROM users WHERE student_id=?", (student_id,))
            else:
                self.conn.close()
                return False, "Username or student ID is required to delete a user"
            self.commit_close(cursor)
            return True, "User deleted successfully"
        except Exception as e:
            self.conn.close()
            return False, f"Error: {str(e)}"

    def add_student(self, data):
        """Add a new student to the database"""
        cursor = self.connect()
        try:
            cursor.execute('''
                INSERT INTO students 
                (name, student_id, email, phone, course, year, department)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                data['name'], data['student_id'], 
                data.get('email', ''), data.get('phone', ''),
                data.get('course', ''), data.get('year', ''),
                data.get('department', '')
            ))
            self.commit_close(cursor)
            return True, "Student added successfully"
        except sqlite3.IntegrityError:
            self.conn.close()
            return False, f"Student ID {data['student_id']} already exists"
        except Exception as e:
            self.conn.close()
            return False, f"Error: {str(e)}"

    def get_all_students(self, limit=None):
        """Get all students from database"""
        cursor = self.connect()
        query = "SELECT student_id, name, email, phone, course, year, department FROM students ORDER BY name"
        if limit:
            query += f" LIMIT {limit}"
        cursor.execute(query)

        columns = [description[0] for description in cursor.description]
        students = []
        for row in cursor.fetchall():
            student_dict = {}
            for i, column in enumerate(columns):
                student_dict[column] = row[i]
            students.append(student_dict)

        self.conn.close()
        return students

    def search_students(self, search_term):
        """Search students by name, ID, or course"""
        cursor = self.connect()
        search_pattern = f"%{search_term}%"
        cursor.execute('''
            SELECT * FROM students 
            WHERE name LIKE ? OR student_id LIKE ? OR course LIKE ? OR department LIKE ?
            ORDER BY name
        ''', (search_pattern, search_pattern, search_pattern, search_pattern))
        students = [dict(row) for row in cursor.fetchall()]
        self.conn.close()
        return students

    def get_student(self, student_id):
        """Get student by ID"""
        cursor = self.connect()
        cursor.execute("SELECT * FROM students WHERE student_id=?", (student_id,))
        row = cursor.fetchone()
        self.conn.close()
        return dict(row) if row else None

    def get_student_attendance_records(self, student_id):
        """Get attendance records for a student"""
        cursor = self.connect()
        cursor.execute('''
            SELECT date, time, status, check_type, late_minutes, notes
            FROM attendance
            WHERE student_id = ?
            ORDER BY date DESC, time DESC
        ''', (student_id,))
        records = [dict(row) for row in cursor.fetchall()]
        self.conn.close()
        return records

    def update_student(self, student_id, data):
        """Update student information"""
        cursor = self.connect()
        try:
            cursor.execute('''
                UPDATE students 
                SET name=?, email=?, phone=?, course=?, year=?, department=?
                WHERE student_id=?
            ''', (
                data['name'], data['email'], data['phone'],
                data['course'], data['year'], data['department'],
                student_id
            ))
            self.commit_close(cursor)
            return True, "Student updated successfully"
        except Exception as e:
            self.conn.close()
            return False, f"Error: {str(e)}"

    def delete_student(self, student_id):
        """Delete a student"""
        cursor = self.connect()
        try:
            cursor.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
            cursor.execute("DELETE FROM students WHERE student_id=?", (student_id,))
            self.commit_close(cursor)
            return True, "Student deleted successfully"
        except Exception as e:
            self.conn.close()
            return False, f"Error: {str(e)}"

    def mark_attendance(self, student_id, status="Present", check_type="Manual", late_minutes=0, notes=""):
        """Mark attendance for a student"""
        cursor = self.connect()
        try:
            today = datetime.date.today().isoformat()
            cursor.execute('''
                SELECT id FROM attendance 
                WHERE student_id=? AND date=?
            ''', (student_id, today))

            if cursor.fetchone():
                self.conn.close()
                return False, "Attendance already marked for today"

            current_time = datetime.datetime.now().strftime("%H:%M:%S")
            cursor.execute('''
                INSERT INTO attendance 
                (student_id, date, time, status, check_type, late_minutes, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (student_id, today, current_time, status, check_type, late_minutes, notes))

            self.commit_close(cursor)
            return True, "Attendance marked successfully"
        except Exception as e:
            self.conn.close()
            return False, f"Error: {str(e)}"

    def get_today_attendance(self):
        """Get today's attendance records"""
        cursor = self.connect()
        today = datetime.date.today().isoformat()

        cursor.execute('''
            SELECT 
                a.time, a.student_id, s.name, a.status, a.check_type, 
                s.course, s.department, a.notes
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.date = ?
            ORDER BY a.time DESC
        ''', (today,))

        columns = [description[0] for description in cursor.description]
        records = []
        for row in cursor.fetchall():
            record_dict = {}
            for i, column in enumerate(columns):
                record_dict[column] = row[i]
            records.append(record_dict)

        self.conn.close()
        return records

    
    def get_attendance_by_date(self, date):
        """Get attendance records for a specific date"""
        cursor = self.connect()
        
        cursor.execute('''
            SELECT 
                a.time, a.student_id, s.name, a.status, a.check_type, 
                a.late_minutes, s.course, s.department
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.date = ?
            ORDER BY a.time
        ''', (date,))
        
        records = [dict(row) for row in cursor.fetchall()]
        self.conn.close()
        return records
    
    def get_student_attendance_history(self, student_id, start_date=None, end_date=None):
        """Get attendance history for a specific student"""
        cursor = self.connect()
        
        if not start_date:
            start_date = "2020-01-01"
        if not end_date:
            end_date = datetime.date.today().isoformat()
        
        cursor.execute('''
            SELECT date, time, status, check_type, late_minutes, notes
            FROM attendance
            WHERE student_id=? AND date BETWEEN ? AND ?
            ORDER BY date DESC
        ''', (student_id, start_date, end_date))
        
        records = [dict(row) for row in cursor.fetchall()]
        self.conn.close()
        return records
    
    def get_attendance_summary(self, date=None):
        """Get attendance summary for a date"""
        if not date:
            date = datetime.date.today().isoformat()
        
        cursor = self.connect()
        
        # Get total students
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        
        # Get attendance for date
        cursor.execute('''
            SELECT 
                COUNT(*) as total_attendance,
                SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END) as absent,
                SUM(CASE WHEN status='Late' THEN 1 ELSE 0 END) as late
            FROM attendance 
            WHERE date=?
        ''', (date,))
        
        summary = cursor.fetchone()
        self.conn.close()
        
        if summary and total_students > 0:
            present = summary[1] or 0
            absent = summary[2] or 0
            late = summary[3] or 0
            
            return {
                'date': date,
                'total_students': total_students,
                'total_attendance': summary[0] or 0,
                'present': present,
                'absent': absent,
                'late': late,
                'absent_students': total_students - (present + late),
                'attendance_rate': ((present + late) / total_students * 100) if total_students > 0 else 0
            }
        
        return {
            'date': date,
            'total_students': total_students,
            'total_attendance': 0,
            'present': 0,
            'absent': 0,
            'late': 0,
            'absent_students': total_students,
            'attendance_rate': 0
        }
    
    def get_monthly_summary(self, year_month):
        """Get monthly attendance summary (YYYY-MM format)"""
        cursor = self.connect()
        
        cursor.execute('''
            SELECT 
                date,
                COUNT(*) as total,
                SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                SUM(CASE WHEN status='Late' THEN 1 ELSE 0 END) as late
            FROM attendance 
            WHERE strftime('%Y-%m', date) = ?
            GROUP BY date
            ORDER BY date
        ''', (year_month,))
        
        records = [dict(row) for row in cursor.fetchall()]
        self.conn.close()
        
        total_days = len(records)
        total_present = sum(record['present'] for record in records)
        total_late = sum(record['late'] for record in records)
        total_attendance = sum(record['total'] for record in records)
        
        return {
            'month': year_month,
            'total_days': total_days,
            'total_attendance': total_attendance,
            'total_present': total_present,
            'total_late': total_late,
            'daily_records': records
        }
    
    def get_student_statistics(self, student_id):
        """Get statistics for a specific student"""
        cursor = self.connect()
        
        # Get total attendance records
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END) as absent,
                SUM(CASE WHEN status='Late' THEN 1 ELSE 0 END) as late
            FROM attendance 
            WHERE student_id=?
        ''', (student_id,))
        
        stats = cursor.fetchone()
        
        # Get recent attendance
        cursor.execute('''
            SELECT date, status 
            FROM attendance 
            WHERE student_id=? 
            ORDER BY date DESC 
            LIMIT 10
        ''', (student_id,))
        
        recent = [dict(row) for row in cursor.fetchall()]
        self.conn.close()
        
        if stats and stats[0] > 0:
            total = stats[0]
            present = stats[1] or 0
            absent = stats[2] or 0
            late = stats[3] or 0
            
            return {
                'total': total,
                'present': present,
                'absent': absent,
                'late': late,
                'attendance_rate': ((present + late) / total * 100),
                'recent_attendance': recent
            }
        
        return {
            'total': 0,
            'present': 0,
            'absent': 0,
            'late': 0,
            'attendance_rate': 0,
            'recent_attendance': []
        }
    
    def export_attendance_csv(self, date, filename=None):
        """Export attendance to CSV file"""
        if not filename:
            filename = f"exports/attendance_{date}.csv"
        
        records = self.get_attendance_by_date(date)
        
        if not records:
            return False, "No attendance records to export"
        
        try:
            os.makedirs('exports', exist_ok=True)
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write header
                writer.writerow(['Time', 'Student ID', 'Name', 'Status', 'Method', 
                               'Late Minutes', 'Course', 'Department'])
                # Write data
                for record in records:
                    writer.writerow([
                        record['time'],
                        record['student_id'],
                        record['name'],
                        record['status'],
                        record['check_type'],
                        record['late_minutes'],
                        record['course'],
                        record['department']
                    ])
            return True, f"Exported to {filename}"
        except Exception as e:
            return False, f"Error exporting: {str(e)}"
    
    def export_students_csv(self, filename=None):
        """Export all students to CSV"""
        if not filename:
            filename = "exports/students_export.csv"
        
        students = self.get_all_students()
        
        if not students:
            return False, "No students to export"
        
        try:
            os.makedirs('exports', exist_ok=True)
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write header
                writer.writerow(['Student ID', 'Name', 'Email', 'Phone', 
                               'Course', 'Year', 'Department', 'Registration Date'])
                # Write data
                for student in students:
                    writer.writerow([
                        student['student_id'],
                        student['name'],
                        student['email'],
                        student['phone'],
                        student['course'],
                        student['year'],
                        student['department'],
                        student['registration_date']
                    ])
            return True, f"Exported to {filename}"
        except Exception as e:
            return False, f"Error exporting: {str(e)}"
    
    def backup_database(self):
        """Create a backup of the database"""
        try:
            import shutil
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = f'backups/attendance_backup_{timestamp}.db'
            shutil.copy2(self.db_name, backup_file)
            return True, f"Backup created: {backup_file}"
        except Exception as e:
            return False, f"Backup failed: {str(e)}"
    
    def get_setting(self, key, default=None):
        """Get a setting value"""
        cursor = self.connect()
        cursor.execute("SELECT value FROM settings WHERE key=?", (key,))
        result = cursor.fetchone()
        self.conn.close()
        return result[0] if result else default
    
    def set_setting(self, key, value):
        """Set a setting value"""
        cursor = self.connect()
        cursor.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        self.commit_close(cursor)
        return True

# Test the database module
if __name__ == "__main__":
    db = AttendanceDatabase()
    
    # Test adding a student
    test_student = {
        'name': 'Test Student',
        'student_id': 'TS001',
        'email': 'test@example.com',
        'phone': '1234567890',
        'course': 'Computer Science',
        'year': 2,
        'department': 'Engineering'
    }
    
    success, message = db.add_student(test_student)
    print(f"Add Student: {success} - {message}")
    
    # Test getting students
    students = db.get_all_students(5)
    print(f"\nTotal Students: {len(students)}")
    
    # Test marking attendance
    success, message = db.mark_attendance('TS001', 'Present', 'Manual')
    print(f"Mark Attendance: {success} - {message}")
    
    # Test getting today's attendance
    today_attendance = db.get_today_attendance()
    print(f"\nToday's Attendance Records: {len(today_attendance)}")
    
    # Test summary
    summary = db.get_attendance_summary()
    print(f"\nAttendance Summary:")
    print(f"  Total Students: {summary['total_students']}")
    print(f"  Present: {summary['present']}")
    print(f"  Attendance Rate: {summary['attendance_rate']:.1f}%")