import cv2
import pickle
import os
import numpy as np

class FaceSystem:
    def __init__(self):
        self.known_faces = []
        self.known_ids = []
        print("✅ Face System Initialized")
        
    def take_photo(self, student_id):
        """Take a photo with camera"""
        try:
            print("📸 Look at the camera...")
            
            # Open camera
            camera = cv2.VideoCapture(0)
            if not camera.isOpened():
                print("❌ Cannot open camera!")
                return False
            
            # Wait for camera to stabilize
            for _ in range(30):
                ret, frame = camera.read()
            
            # Take photo
            ret, frame = camera.read()
            
            if ret:
                # Save photo
                filename = f"faces/{student_id}.jpg"
                cv2.imwrite(filename, frame)
                print(f"✅ Photo saved: {filename}")
                
                # Close camera
                camera.release()
                cv2.destroyAllWindows()
                return True
            else:
                print("❌ Failed to capture image")
                camera.release()
                cv2.destroyAllWindows()
                return False
                
        except Exception as e:
            print(f"❌ Camera error: {e}")
            return False
    
    def recognize_from_camera(self):
        """Simple face recognition (placeholder for actual recognition)"""
        print("⚠️ Basic face recognition running...")
        print("Press 'Q' to stop scanning")
        
        try:
            camera = cv2.VideoCapture(0)
            if not camera.isOpened():
                print("❌ Cannot open camera!")
                return []
            
            recognized_ids = []
            
            for _ in range(50):  # Scan for 50 frames
                ret, frame = camera.read()
                if not ret:
                    break
                
                # Display frame
                cv2.imshow('Face Recognition - Press Q to quit', frame)
                
                # Check for 'Q' key press
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                # Simulate recognition (in real app, this would do actual face recognition)
                # For now, just return empty list
            
            camera.release()
            cv2.destroyAllWindows()
            
            return recognized_ids
            
        except Exception as e:
            print(f"❌ Recognition error: {e}")
            return []