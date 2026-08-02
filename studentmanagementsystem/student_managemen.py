import json
import os
import random
import smtplib
from email.message import EmailMessage

# Data file stores users and their student records.
DATA_FILE = "student_management_data.json"

# Email settings for OTP delivery.
# To enable real email sending, fill in EMAIL_SENDER and EMAIL_PASSWORD.
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER = ""  # e.g. "youremail@gmail.com"
EMAIL_PASSWORD = ""  # app password or email password


def load_data():
    """Load users and student records from disk."""
    if not os.path.exists(DATA_FILE):
        return {"users": []}

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        return {"users": []}


def save_data(data):
    """Save users and student records to disk."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def find_user(data, email):
    """Return a user by email, or None if not found."""
    email = email.strip().lower()
    for user in data["users"]:
        if user["email"] == email:
            return user
    return None


def ensure_admin_user(data):
    """Create a default admin account if it does not exist."""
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
        print("Default admin created: admin@admin.com / admin123")


def send_otp_email(email, otp):
    """Send a 4-digit OTP to the user's registered email address."""
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print("\nEmail sending is not configured.")
        print(f"For testing, your OTP is: {otp}")
        return False

    try:
        message = EmailMessage()
        message["Subject"] = "Your password reset OTP"
        message["From"] = EMAIL_SENDER
        message["To"] = email
        message.set_content(
            f"Your password reset OTP is {otp}.\n" "Enter this code in the application to reset your password."
        )

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
            smtp.send_message(message)

        print("OTP sent to your email address.")
        return True
    except Exception as error:
        print("Failed to send email:", error)
        print(f"For testing, your OTP is: {otp}")
        return False


def generate_otp():
    """Create a 4-digit OTP code."""
    return str(random.randint(1000, 9999))


def sign_up(data):
    """Register a new user account."""
    print("\n--- Sign Up ---")
    name = input("Enter your name: ").strip()
    email = input("Enter your email: ").strip().lower()
    password = input("Enter your password: ").strip()

    if not name or not email or not password:
        print("Please enter all fields to sign up.")
        return

    if find_user(data, email):
        print("This email is already registered. Please log in instead.")
        return

    new_user = {
        "name": name,
        "email": email,
        "password": password,
        "students": []
    }
    data["users"].append(new_user)
    save_data(data)
    print(f"\nSign up complete! You can now log in with {email}.")


def log_in(data):
    """Log in to an existing account."""
    print("\n--- Log In ---")
    email = input("Email: ").strip().lower()
    password = input("Password: ").strip()

    user = find_user(data, email)
    if user and user["password"] == password:
        print(f"\nWelcome back, {user['name']}!")
        return user

    print("Email or password is incorrect.")
    return None


def reset_password(data):
    """Allow the user to reset their password with current password or email OTP."""
    print("\n--- Reset Password ---")
    email = input("Enter your registered email: ").strip().lower()
    user = find_user(data, email)

    if not user:
        print("No account found with this email.")
        return

    print("\nChoose a reset method:")
    print("1. I remember my current password")
    print("2. Send OTP to registered email")
    print("3. Back")
    choice = input("Enter your choice: ").strip()

    if choice == "1":
        current_password = input("Enter your current password: ").strip()
        if current_password != user["password"]:
            print("Current password is incorrect.")
            return
        new_password = input("Enter your new password: ").strip()
        if not new_password:
            print("Password cannot be empty.")
            return
        user["password"] = new_password
        save_data(data)
        print("Password changed successfully.")

    elif choice == "2":
        otp = generate_otp()
        used_email = user["email"]
        send_otp_email(used_email, otp)
        entered_otp = input("Enter the 4-digit OTP: ").strip()
        if entered_otp != otp:
            print("Invalid OTP. Password reset cancelled.")
            return

        new_password = input("Enter your new password: ").strip()
        if not new_password:
            print("Password cannot be empty.")
            return
        user["password"] = new_password
        save_data(data)
        print("Password changed successfully.")

    elif choice == "3":
        print("Going back to main menu.")

    else:
        print("Invalid choice.")


def add_student(user, data):
    """Add a student record for the logged-in user."""
    print("\n--- Add Student ---")
    name = input("Enter student name: ").strip()
    roll = input("Enter roll number: ").strip()
    course = input("Enter course: ").strip()

    if not name or not roll or not course:
        print("All fields are required.")
        return

    student = {"name": name, "roll": roll, "course": course}
    user["students"].append(student)
    save_data(data)
    print("Student added successfully.")


def view_students(user):
    """Show all students for the logged-in user."""
    print("\n--- Student List ---")
    if len(user["students"]) == 0:
        print("No students found.")
        return

    for student in user["students"]:
        print("------------------------")
        print("Name:", student["name"])
        print("Roll:", student["roll"])
        print("Course:", student["course"])


def search_student(user):
    """Search for a student by roll number."""
    print("\n--- Search Student ---")
    roll = input("Enter roll number: ").strip()

    for student in user["students"]:
        if student["roll"] == roll:
            print("\nStudent found:")
            print("Name:", student["name"])
            print("Course:", student["course"])
            return

    print("Student not found.")


def delete_student(user, data):
    """Delete a student record by roll number."""
    print("\n--- Delete Student ---")
    roll = input("Enter roll number: ").strip()

    for student in user["students"]:
        if student["roll"] == roll:
            user["students"].remove(student)
            save_data(data)
            print("Student deleted successfully.")
            return

    print("Student not found.")


def view_all_users(data):
    """Admin-only option to view all registered users."""
    print("\n--- Registered Users ---")
    if len(data["users"]) == 0:
        print("No registered users.")
        return

    for user in data["users"]:
        print("------------------------")
        print("Name:", user["name"])
        print("Email:", user["email"])
        print("Student records:", len(user["students"]))


def user_menu(user, data):
    """Show menu for the logged-in user."""
    while True:
        print(f"\nLogged in as: {user['name']} ({user['email']})")
        print("1. Add Student")
        print("2. View Students")
        print("3. Search Student")
        print("4. Delete Student")
        if user["email"] == "admin@admin.com":
            print("5. View All Users")
            print("6. Log Out")
        else:
            print("5. Log Out")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student(user, data)
        elif choice == "2":
            view_students(user)
        elif choice == "3":
            search_student(user)
        elif choice == "4":
            delete_student(user, data)
        elif choice == "5" and user["email"] == "admin@admin.com":
            view_all_users(data)
        elif choice == "5" and user["email"] != "admin@admin.com":
            print("Logging out...")
            break
        elif choice == "6" and user["email"] == "admin@admin.com":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please enter a number from the menu.")


def main():
    data = load_data()
    ensure_admin_user(data)

    print("Welcome to the Student Management Application!")
    while True:
        print("\n--- Main Menu ---")
        print("1. Sign Up")
        print("2. Log In")
        print("3. Reset Password")
        print("4. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            sign_up(data)
        elif choice == "2":
            user = log_in(data)
            if user:
                user_menu(user, data)
        elif choice == "3":
            reset_password(data)
        elif choice == "4":
            print("Thank you for using the application. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()  
    