# EduPredict AI – Teacher Portal

A beginner-friendly Flask project for a B.Sc. Computer Science demonstration.

## Features
- Teacher-only login
- Dashboard with student and performance counts
- Add and search students
- Enter subject-wise academic marks
- Estimated performance prediction
- Performance summary
- Download CSV report

## Technology
Python, Flask, HTML, CSS, Bootstrap 5, JavaScript, CSV file storage.

## Run in VS Code (Windows)
1. Extract the ZIP file.
2. Open the `EduPredict-AI` folder in VS Code (File > Open Folder).
3. Open Terminal > New Terminal.
4. Create a virtual environment:
   `python -m venv venv`
5. Activate it in PowerShell:
   `.\venv\Scripts\Activate.ps1`
   If PowerShell blocks activation, run:
   `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
   Then activate again.
6. Install packages:
   `python -m pip install -r requirements.txt`
7. Start the website:
   `python app.py`
8. Open this address in your browser:
   `http://127.0.0.1:5000`

## Demo login
Username: `teacher`
Password: `teacher123`

## Important project note
This starter version uses a transparent weighted-score baseline for predictions and CSV storage (no SQL database).
It is suitable for learning and a classroom prototype, not validated for real student assessment.
For a genuine ML model, collect a sufficiently large, consented historical dataset with actual board outcomes,
train and evaluate the model, and document its accuracy and limitations.

Press Ctrl+C in the VS Code terminal to stop the local server.
