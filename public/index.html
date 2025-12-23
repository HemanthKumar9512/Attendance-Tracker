"""
Global Web Attendance System with Firebase
"""

from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
import datetime
import json
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this!
CORS(app)

# Initialize database
def init_db():
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Create tables if they don't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'admin'
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            course TEXT,
            year INTEGER,
            department TEXT,
            registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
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
    
    # Create default admin user if not exists
    cursor.execute("SELECT * FROM users WHERE username='admin'")
    if not cursor.fetchone():
        hashed_password = generate_password_hash('admin123')
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ('admin', hashed_password, 'admin')
        )
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# ========== AUTHENTICATION ROUTES ==========

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user[2], password):
        session['user_id'] = user[0]
        session['username'] = user[1]
        session['role'] = user[3]
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': {
                'id': user[0],
                'username': user[1],
                'role': user[3]
            }
        })
    
    return jsonify({'success': False, 'message': 'Invalid credentials'})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': 'Logged out'})

# ========== STUDENT ROUTES ==========

@app.route('/api/students', methods=['GET'])
def get_students():
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY name")
    students = cursor.fetchall()
    conn.close()
    
    student_list = []
    for student in students:
        student_list.append({
            'id': student[0],
            'student_id': student[1],
            'name': student[2],
            'email': student[3],
            'phone': student[4],
            'course': student[5],
            'year': student[6],
            'department': student[7],
            'registration_date': student[8]
        })
    
    return jsonify({'success': True, 'students': student_list})

@app.route('/api/students', methods=['POST'])
def add_student():
    data = request.json
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO students 
            (student_id, name, email, phone, course, year, department)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['student_id'], data['name'], 
            data.get('email', ''), data.get('phone', ''),
            data.get('course', ''), data.get('year', ''),
            data.get('department', '')
        ))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Student added successfully'})
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'success': False, 'message': 'Student ID already exists'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)})

# ========== ATTENDANCE ROUTES ==========

@app.route('/api/attendance', methods=['POST'])
def mark_attendance():
    data = request.json
    student_id = data['student_id']
    status = data.get('status', 'Present')
    check_type = data.get('check_type', 'Manual')
    
    today = datetime.date.today().isoformat()
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    try:
        # Check if already marked today
        cursor.execute('''
            SELECT id FROM attendance 
            WHERE student_id=? AND date=?
        ''', (student_id, today))
        
        if cursor.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': 'Attendance already marked for today'})
        
        # Mark attendance
        cursor.execute('''
            INSERT INTO attendance 
            (student_id, date, time, status, check_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (student_id, today, current_time, status, check_type))
        
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Attendance marked successfully'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/attendance/today', methods=['GET'])
def get_today_attendance():
    today = datetime.date.today().isoformat()
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.time, a.student_id, s.name, a.status, a.check_type, s.course
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE a.date = ?
        ORDER BY a.time DESC
    ''', (today,))
    
    records = cursor.fetchall()
    conn.close()
    
    attendance_list = []
    for record in records:
        attendance_list.append({
            'time': record[0],
            'student_id': record[1],
            'name': record[2],
            'status': record[3],
            'check_type': record[4],
            'course': record[5]
        })
    
    return jsonify({'success': True, 'attendance': attendance_list})

# ========== STATISTICS ROUTES ==========

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    today = datetime.date.today().isoformat()
    
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Total students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]
    
    # Today's attendance
    cursor.execute('''
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
            SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END) as absent,
            SUM(CASE WHEN status='Late' THEN 1 ELSE 0 END) as late
        FROM attendance 
        WHERE date=?
    ''', (today,))
    
    stats = cursor.fetchone()
    conn.close()
    
    if stats and total_students > 0:
        present = stats[1] or 0
        late = stats[3] or 0
        attendance_rate = ((present + late) / total_students * 100) if total_students > 0 else 0
        
        return jsonify({
            'success': True,
            'statistics': {
                'total_students': total_students,
                'present_today': present,
                'absent_today': total_students - (present + late),
                'late_today': late,
                'attendance_rate': round(attendance_rate, 1)
            }
        })
    
    return jsonify({
        'success': True,
        'statistics': {
            'total_students': total_students,
            'present_today': 0,
            'absent_today': total_students,
            'late_today': 0,
            'attendance_rate': 0
        }
    })

# ========== FACE RECOGNITION ROUTES ==========

@app.route('/api/face/register', methods=['POST'])
def register_face():
    # This would handle face registration
    # For now, return placeholder
    return jsonify({
        'success': True,
        'message': 'Face registration endpoint ready'
    })

@app.route('/api/face/recognize', methods=['POST'])
def recognize_face():
    # This would handle face recognition
    return jsonify({
        'success': True,
        'message': 'Face recognition endpoint ready'
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)