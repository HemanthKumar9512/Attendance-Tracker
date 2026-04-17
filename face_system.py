import cv2
import os
import numpy as np
from PIL import Image

class FaceSystem:
    def __init__(self):
        self.faces_dir = 'faces'
        os.makedirs(self.faces_dir, exist_ok=True)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.orb = cv2.ORB_create(nfeatures=1000)
        self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        print('Face System initialized with OpenCV face matching support')

    def save_face_image(self, image, path):
        if isinstance(image, str):
            return image
        if hasattr(image, 'read'):
            image = Image.open(image).convert('RGB')
            image.save(path)
            return path
        if isinstance(image, np.ndarray):
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(image)
            image.save(path)
            return path
        raise ValueError('Unsupported image type for saving face image.')

    def _detect_face(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(80, 80),
        )
        if len(faces) == 0:
            return None
        faces = sorted(faces, key=lambda rect: rect[2] * rect[3], reverse=True)
        x, y, w, h = faces[0]
        face = image[y:y + h, x:x + w]
        return face

    def _compute_descriptors(self, image):
        face = self._detect_face(image)
        if face is None:
            return None
        gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
        keypoints, descriptors = self.orb.detectAndCompute(gray, None)
        return descriptors

    def _load_known_faces(self):
        known = []
        for filename in os.listdir(self.faces_dir):
            path = os.path.join(self.faces_dir, filename)
            if not os.path.isfile(path):
                continue
            student_id, ext = os.path.splitext(filename)
            if ext.lower() not in ['.jpg', '.jpeg', '.png']:
                continue
            image = cv2.imread(path)
            if image is None:
                continue
            descriptors = self._compute_descriptors(image)
            if descriptors is None:
                continue
            known.append({'student_id': student_id, 'descriptors': descriptors})
        return known

    def _match_descriptors(self, query_descriptors, known_descriptors):
        if query_descriptors is None or known_descriptors is None:
            return 0
        matches = self.matcher.knnMatch(query_descriptors, known_descriptors, k=2)
        good_matches = []
        for m_n in matches:
            if len(m_n) != 2:
                continue
            m, n = m_n
            if m.distance < 0.75 * n.distance:
                good_matches.append(m)
        return len(good_matches)

    def _recognize_image(self, image):
        query_descriptors = self._compute_descriptors(image)
        if query_descriptors is None:
            return None
        known_faces = self._load_known_faces()
        best_match = None
        best_score = 0
        for known in known_faces:
            score = self._match_descriptors(query_descriptors, known['descriptors'])
            if score > best_score:
                best_score = score
                best_match = known['student_id']
        if best_score >= 15:
            return best_match
        return None

    def take_photo(self, student_id):
        try:
            camera = cv2.VideoCapture(0)
            if not camera.isOpened():
                print('Cannot open camera!')
                return False
            for _ in range(30):
                ret, frame = camera.read()
            ret, frame = camera.read()
            camera.release()
            if not ret or frame is None:
                print('Failed to capture image')
                return False
            face = self._detect_face(frame)
            if face is not None:
                frame = face
            filename = os.path.join(self.faces_dir, f'{student_id}.jpg')
            self.save_face_image(frame, filename)
            print(f'Photo saved: {filename}')
            return True
        except Exception as e:
            print(f'Camera error: {e}')
            return False

    def recognize_from_camera(self, max_frames=80):
        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            print('Cannot open camera!')
            return []
        recognized_ids = set()
        print('Face recognition running. Press Q to stop.')
        for _ in range(max_frames):
            ret, frame = camera.read()
            if not ret or frame is None:
                break
            student_id = self._recognize_image(frame)
            if student_id is not None:
                recognized_ids.add(student_id)
            cv2.imshow('Face Recognition - Press Q to quit', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        camera.release()
        cv2.destroyAllWindows()
        return list(recognized_ids)
