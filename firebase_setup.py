"""
Firebase Setup for Global Access
"""

import firebase_admin
from firebase_admin import credentials, firestore, auth, storage
import os

# Initialize Firebase
def init_firebase():
    try:
        # Create service account key file
        service_key = {
            "type": "service_account",
            # You'll get this from Firebase Console
        }
        
        # Save to file
        with open('serviceAccountKey.json', 'w') as f:
            import json
            json.dump(service_key, f)
        
        # Initialize
        cred = credentials.Certificate('serviceAccountKey.json')
        firebase_admin.initialize_app(cred, {
            'storageBucket': 'attendance-system-global.appspot.com'
        })
        
        print("✅ Firebase initialized successfully!")
        return True
    except Exception as e:
        print(f"❌ Firebase init error: {e}")
        return False

# Get Firestore database
def get_db():
    return firestore.client()

# Get Storage bucket
def get_storage():
    return storage.bucket()

# Example: Save attendance to Firebase
def save_attendance_to_firebase(student_id, status, check_type):
    try:
        db = get_db()
        import datetime
        
        attendance_data = {
            'student_id': student_id,
            'status': status,
            'check_type': check_type,
            'timestamp': datetime.datetime.now(),
            'date': datetime.date.today().isoformat()
        }
        
        # Add to Firestore
        db.collection('attendance').add(attendance_data)
        print(f"✅ Attendance saved to Firebase: {student_id}")
        return True
    except Exception as e:
        print(f"❌ Firebase save error: {e}")
        return False

# Example: Get attendance from Firebase
def get_attendance_from_firebase(date=None):
    try:
        db = get_db()
        import datetime
        
        if not date:
            date = datetime.date.today().isoformat()
        
        attendance_ref = db.collection('attendance')
        query = attendance_ref.where('date', '==', date)
        results = query.get()
        
        attendance_list = []
        for doc in results:
            data = doc.to_dict()
            data['id'] = doc.id
            attendance_list.append(data)
        
        return attendance_list
    except Exception as e:
        print(f"❌ Firebase get error: {e}")
        return []