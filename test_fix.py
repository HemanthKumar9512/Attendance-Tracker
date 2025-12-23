import sqlite3
import os

def fix_database():
    """Fix the database schema if needed"""
    if not os.path.exists('attendance.db'):
        print("Database file not found, creating new one...")
        return
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Check if students table exists and has the right columns
    cursor.execute("PRAGMA table_info(students)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Current student table columns:", column_names)
    
    # Add missing columns if needed
    if 'department' not in column_names:
        print("Adding 'department' column...")
        cursor.execute("ALTER TABLE students ADD COLUMN department TEXT")
    
    if 'year' not in column_names:
        print("Adding 'year' column...")
        cursor.execute("ALTER TABLE students ADD COLUMN year INTEGER")
    
    conn.commit()
    conn.close()
    print("Database schema fixed!")

if __name__ == "__main__":
    fix_database()