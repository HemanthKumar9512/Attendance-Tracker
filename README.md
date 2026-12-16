# Face-Recognition Attendance System

A desktop app that marks student attendance from a webcam using OpenCV face detection and the LBPH recogniser, stores records in SQLite, and gives the admin an analytics view with CSV export and low-attendance alerts.

![Screenshot](docs/screenshot.png) <!-- add a screenshot with NO real student faces -->

## Results
| Metric | Value |
|---|---|
| Recognition accuracy | ~94% on a 200-student dataset |
| Time to mark one student | [x] s |

## How it works
1. **Register:** capture [N] face images per student → saved locally (not committed to Git).
2. **Train:** LBPH recogniser trained on the registered faces.
3. **Scan:** Haar cascade finds faces in the webcam stream → LBPH predicts the student → attendance is logged in SQLite.
4. **Report:** dashboard shows attendance %, exports CSV, flags students below the minimum.

## Project structure
```
attendance_gui.py   Tkinter desktop GUI
face_system.py      face capture, training, recognition (OpenCV)
database.py         SQLite data layer
faces/              local face images (git-ignored)
```

## Run
```bash
pip install -r requirements.txt
python attendance_gui.py
```

> Privacy: face images and the attendance database are created locally on first run and are never pushed to GitHub.

## Tech
Python · OpenCV (Haar cascade + LBPH) · SQLite · Tkinter · Pandas
