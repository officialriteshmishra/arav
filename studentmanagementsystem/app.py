from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import os
import random
import smtplib
from email.message import EmailMessage

app = Flask(__name__)
app.secret_key = "replace-this-with-a-random-secret"
DATA_FILE = "student_management_data.json"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER = ""  # e.g. "youremail@gmail.com"
EMAIL_PASSWORD = ""  # app password or email password


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"users": []}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        return {"users": []}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def find_user(data, email):
    email = email.strip().lower()
    for user in data["users"]:
        if user["email"] == email:
            return user
    return None


def ensure_admin_user(data):
    admin_email = "admin@admin.com"
    if not find_user(data, admin_email):
        admin = {
            "name": "Admin",
            "email": admin_email,
            "password": "admin123",
            "students": []
        }
        data["users"].append(admin)
        save_data(data)


def send_otp_email(email, otp):
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        return False, otp

    try:
        message = EmailMessage()
        message["Subject"] = "Your password reset OTP"
        message["From"] = EMAIL_SENDER
        message["To"] = email
        message.set_content(
            f"Your password reset OTP is {otp}.\nEnter this code in the application to reset your password."
        )

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
            smtp.send_message(message)

        return True, None
    except Exception:
        return False, otp


def generate_otp():
    return str(random.randint(1000, 9999))


def get_current_user(data):
    email = session.get("user_email")
    if not email:
        return None
    return find_user(data, email)


@app.route("/")
def index():
    if "user_email" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    data = load_data()
    ensure_admin_user(data)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        confirm = request.form.get("confirm", "").strip()

        if not name or not email or not password:
            flash("Please fill in all fields.")
        elif password != confirm:
            flash("Passwords do not match.")
        elif find_user(data, email):
            flash("This email is already registered. Please log in.")
        else:
            user = {"name": name, "email": email, "password": password, "students": []}
            data["users"].append(user)
            save_data(data)
            flash("Sign up complete. You can now log in.")
            return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    data = load_data()
    ensure_admin_user(data)

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        user = find_user(data, email)

        if user and user["password"] == password:
            session["user_email"] = user["email"]
            flash(f"Welcome back, {user['name']}!")
            return redirect(url_for("dashboard"))

        flash("Email or password is incorrect.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    data = load_data()
    user = get_current_user(data)
    if not user:
        return redirect(url_for("login"))

    search_roll = request.args.get("search", "").strip()
    search_result = None
    if search_roll:
        search_result = next((student for student in user["students"] if student["roll"] == search_roll), None)

    return render_template(
        "dashboard.html",
        user=user,
        students=user["students"],
        search_result=search_result,
        search_roll=search_roll,
    )


@app.route("/add-student", methods=["POST"])
def add_student():
    data = load_data()
    user = get_current_user(data)
    if not user:
        return redirect(url_for("login"))

    name = request.form.get("name", "").strip()
    roll = request.form.get("roll", "").strip()
    course = request.form.get("course", "").strip()

    if not name or not roll or not course:
        flash("All student fields are required.")
    else:
        user["students"].append({"name": name, "roll": roll, "course": course})
        save_data(data)
        flash("Student added successfully.")

    return redirect(url_for("dashboard"))


@app.route("/delete-student", methods=["POST"])
def delete_student():
    data = load_data()
    user = get_current_user(data)
    if not user:
        return redirect(url_for("login"))

    roll = request.form.get("roll", "").strip()
    student = next((s for s in user["students"] if s["roll"] == roll), None)
    if student:
        user["students"].remove(student)
        save_data(data)
        flash("Student deleted successfully.")
    else:
        flash("Student not found.")

    return redirect(url_for("dashboard"))


@app.route("/search-student", methods=["POST"])
def search_student():
    roll = request.form.get("roll", "").strip()
    if not roll:
        flash("Please enter a roll number to search.")
        return redirect(url_for("dashboard"))
    return redirect(url_for("dashboard", search=roll))


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    data = load_data()
    ensure_admin_user(data)
    if request.method == "POST":
        method = request.form.get("method")
        email = request.form.get("email", "").strip().lower()
        user = find_user(data, email)

        if not user:
            flash("No account found with that email.")
            return redirect(url_for("forgot_password"))

        if method == "current":
            current_password = request.form.get("current_password", "").strip()
            new_password = request.form.get("new_password", "").strip()

            if current_password != user["password"]:
                flash("Current password is incorrect.")
            elif not new_password:
                flash("New password cannot be empty.")
            else:
                user["password"] = new_password
                save_data(data)
                flash("Password changed successfully.")
                return redirect(url_for("login"))

        elif method == "otp-send":
            otp = generate_otp()
            success, debug_otp = send_otp_email(email, otp)
            session["reset_email"] = email
            session["reset_otp"] = otp
            if success:
                flash("OTP has been sent to your registered email.")
            else:
                flash(f"Email sending not configured. Use OTP: {debug_otp}")
            return redirect(url_for("forgot_password"))

        elif method == "otp-verify":
            otp_code = request.form.get("otp", "").strip()
            new_password = request.form.get("new_password", "").strip()
            reset_email = session.get("reset_email")
            reset_otp = session.get("reset_otp")

            if not reset_email or reset_email != email:
                flash("Please request an OTP first.")
            elif otp_code != reset_otp:
                flash("Invalid OTP.")
            elif not new_password:
                flash("New password cannot be empty.")
            else:
                user["password"] = new_password
                save_data(data)
                session.pop("reset_email", None)
                session.pop("reset_otp", None)
                flash("Password changed successfully.")
                return redirect(url_for("login"))

        else:
            flash("Please choose a valid reset method.")

    return render_template("forgot_password.html")


if __name__ == "__main__":
    data = load_data()
    ensure_admin_user(data)
    app.run(debug=True)
