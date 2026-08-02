# EduTrack

EduTrack is a simple web-based student management system built with Flask.
It works on both Windows and Android devices through a web browser.

## Features

- Sign up and log in as a user
- Add, view, search, and delete student records
- Reset password with current password or OTP verification
- User-specific student lists
- Responsive UI for browser access on Android and Windows

## Setup (Windows)

1. Open PowerShell in the project folder.
2. Run `setup.bat` to install Flask.
3. Run `run_app.bat` to start the app.
4. Open `http://127.0.0.1:5000` in your browser.

## Setup (Android)

1. Ensure your Android phone is on the same Wi-Fi network as your Windows PC.
2. Start the app on Windows by running `run_app.bat`.
3. Find the PC's local IP address (e.g. `192.168.1.10`).
4. Open a browser on Android and go to `http://<PC_IP>:5000`.

## Notes

- Real OTP email sending requires setting `EMAIL_SENDER` and `EMAIL_PASSWORD` in `app.py`.
- You can rename the app title in `templates/base.html` and `templates/index.html`.
