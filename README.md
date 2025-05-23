# Dermatology Appointment System

## Overview
This project is a simple web application for managing dermatology appointments. It provides a backend API built with Flask and a basic frontend for user interaction. Users can book appointments, and the system includes placeholders for managing patients and doctors, as well as simulated email notifications.

## Features
*   Book new appointments.
*   View existing appointments.
*   Add new patients (as part of the appointment booking process).
*   Add new doctors.
*   View lists of patients and doctors (via API, doctors also listed on frontend).
*   Simulated email notifications for appointment confirmations (output to console).
*   Basic frontend interface to interact with the system.
*   RESTful API for managing appointments, patients, and doctors.

## Prerequisites
*   Python 3.x
*   Flask (`pip install Flask`)
*   `sqlite3` (usually included with Python standard library)

## Setup & Installation
1.  **Clone the Repository:**
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```
    (Replace `<repository_url>` and `<repository_directory>` with the actual URL and directory name if applicable. If downloaded as a ZIP, extract it.)

2.  **Install Dependencies:**
    It's recommended to use a virtual environment:
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```
    Install Flask:
    ```bash
    pip install Flask
    ```

3.  **Database Setup:**
    The SQLite database file `appointments.db` will be created automatically in the `/app` directory (relative to where `app.py` is run, which is the root in this project) when the application first starts and defines the schema if the file doesn't exist. The schema (tables: `patients`, `doctors`, `appointments`) is defined within `app.py` when it initializes the database. If `appointments.db` is already provided, the application will use it.

## Running the Application
1.  **Start the Flask Development Server:**
    Navigate to the root directory of the project (where `app.py` is located) and run:
    ```bash
    python app.py
    ```
    You should see output indicating the server is running, typically including:
    ```
     * Running on http://127.0.0.1:5000/ (Press CTRL+C to quit)
     * Debug mode: on
    ```

2.  **Access the Application:**
    Open your web browser and go to:
    [http://127.0.0.1:5000/](http://127.0.0.1:5000/)

## How to Use/Test

### Accessing the Frontend
Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/) in your web browser.

### Booking an Appointment
1.  Navigate to the "Book New Appointment" section on the homepage.
2.  **Select a Patient:**
    *   Choose an existing patient from the dropdown.
    *   Or, select "-- Add New Patient --" to reveal fields for a new patient. Fill in the name (required), email, and phone. The new patient will be created and then selected.
3.  **Select a Doctor:** Choose from the list of available doctors. If no doctors are present, you can add one using the "Manage Doctors" section.
4.  **Choose Date and Time:** Select the desired date and time for the appointment.
5.  **Add Notes (Optional):** Include any relevant notes for the appointment.
6.  Click "Book Appointment".
7.  A confirmation message will appear on the page. An appointment confirmation "email" will be printed to the console where `app.py` is running.

### Viewing Appointments
*   The "Current Appointments" section on the homepage lists all booked appointments, showing details like patient name, doctor name, date, time, status, and notes.
*   The list updates automatically after booking a new appointment.

### Managing Doctors
*   Navigate to the "Manage Doctors" section.
*   **Add New Doctor:**
    1.  Enter the doctor's name (required) and specialty (optional).
    2.  Click "Add Doctor".
    3.  A message will confirm success or failure. The list of "Existing Doctors" and the "Doctor" dropdown in the booking form will update.
*   **View Existing Doctors:** A list of doctors and their specialties is displayed in this section.

### API Endpoints (for advanced testing)
You can test the API endpoints directly using tools like `curl` or Postman. The API base URL is `http://127.0.0.1:5000`.

*   **Appointments:**
    *   `GET /appointments`: Retrieve all appointments.
    *   `POST /appointments`: Create a new appointment.
        *   Payload example:
            ```json
            {
                "patient_id": 1,
                "doctor_id": 1,
                "appointment_date": "2024-07-30",
                "appointment_time": "14:00",
                "notes": "Annual check-up"
            }
            ```
    *   `GET /appointments/<id>`: Retrieve a specific appointment.
    *   `PUT /appointments/<id>`: Update an existing appointment.
    *   `DELETE /appointments/<id>`: Delete an appointment.

*   **Patients:**
    *   `GET /patients`: Retrieve all patients.
    *   `POST /patients`: Create a new patient.
        *   Payload example:
            ```json
            {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "phone": "123-456-7890"
            }
            ```

*   **Doctors:**
    *   `GET /doctors`: Retrieve all doctors.
    *   `POST /doctors`: Create a new doctor.
        *   Payload example:
            ```json
            {
                "name": "Dr. Emily White",
                "specialty": "Pediatrics"
            }
            ```

## Email Notifications
*   Email notifications for new appointments are currently **simulated**. Instead of sending a real email, the details of the email (recipient, subject, body) are printed to the console where the Flask application (`app.py`) is running.
*   The designated recipient email address for these notifications, if the patient's email is not found in the database, is `alejoarias@gmail.com`.
*   For instructions on how to integrate a real email service (like SendGrid or Flask-Mail), please refer to the comments within the `send_email_notification` function in `app.py`.

## Project Structure
```
.
├── app.py                # Main Flask application, API logic, database schema
├── static/
│   ├── index.html        # Frontend HTML structure
│   ├── style.css         # CSS styles for the frontend
│   └── script.js         # JavaScript for frontend interactivity & API calls
├── appointments.db       # SQLite database file (created automatically)
└── README.md             # This file
```

This `README.md` provides comprehensive instructions for setting up, running, and testing the Dermatology Appointment System.
It covers all the requested sections, including prerequisites, installation, running the server, using the frontend, testing API endpoints, and an explanation of the simulated email notifications.
The project structure is also outlined.
