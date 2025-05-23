import sqlite3
from flask import Flask, request, jsonify, g

DATABASE = '/app/appointments.db'

app = Flask(__name__)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row # This allows accessing columns by name
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def serve_index():
    return app.send_static_file('index.html')

# The original index route is replaced by serve_index

@app.route('/appointments', methods=['POST'])
def create_appointment():
    data = request.get_json()

    required_fields = ['patient_id', 'doctor_id', 'appointment_date', 'appointment_time']
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400

    patient_id = data['patient_id']
    doctor_id = data['doctor_id']
    appointment_date = data['appointment_date']
    appointment_time = data['appointment_time']
    notes = data.get('notes') # Optional field

    try:
        db = get_db()
        cursor = db.execute(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, notes) VALUES (?, ?, ?, ?, ?)",
            (patient_id, doctor_id, appointment_date, appointment_time, notes)
        )
        db.commit()
        new_appointment_id = cursor.lastrowid

        # Fetch patient and doctor names for the email
        patient_cursor = db.execute("SELECT name, email FROM patients WHERE id = ?", (patient_id,))
        patient_data = patient_cursor.fetchone()
        doctor_cursor = db.execute("SELECT name FROM doctors WHERE id = ?", (doctor_id,))
        doctor_data = doctor_cursor.fetchone()

        patient_name = patient_data['name'] if patient_data else "N/A"
        # Use patient's email if available, otherwise the hardcoded one
        recipient_email_actual = patient_data['email'] if patient_data and patient_data['email'] else "alejoarias@gmail.com"
        doctor_name = doctor_data['name'] if doctor_data else "N/A"

        # Send email notification
        email_subject = "Appointment Confirmation"
        email_body = (
            f"Dear {patient_name},\n\n"
            f"Your appointment has been successfully booked.\n\n"
            f"Details:\n"
            f"- Doctor: {doctor_name}\n"
            f"- Date: {appointment_date}\n"
            f"- Time: {appointment_time}\n"
        )
        if notes:
            email_body += f"- Notes: {notes}\n"
        email_body += "\nThank you for choosing our clinic."

        send_email_notification(recipient_email_actual, email_subject, email_body)
        
        return jsonify({"message": "Appointment created successfully", "appointment_id": new_appointment_id}), 201
    except sqlite3.IntegrityError:
        # This could happen if patient_id or doctor_id does not exist (due to FOREIGN KEY constraints)
        return jsonify({"error": "Invalid patient_id or doctor_id, or data mismatch"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/appointments', methods=['GET'])
def get_appointments():
    try:
        db = get_db()
        cursor = db.execute("""
            SELECT
                a.id,
                p.name as patient_name,
                d.name as doctor_name,
                a.appointment_date,
                a.appointment_time,
                a.status,
                a.notes
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
        """)
        appointments = [dict(row) for row in cursor.fetchall()]
        return jsonify(appointments), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/appointments/<int:appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    try:
        db = get_db()
        cursor = db.execute("""
            SELECT
                a.id,
                p.name as patient_name,
                d.name as doctor_name,
                a.appointment_date,
                a.appointment_time,
                a.status,
                a.notes
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE a.id = ?
        """, (appointment_id,))
        appointment = cursor.fetchone()

        if appointment is None:
            return jsonify({"error": "Appointment not found"}), 404
        return jsonify(dict(appointment)), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/appointments/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided to update"}), 400

    db = get_db()
    # Check if appointment exists
    cursor = db.execute("SELECT * FROM appointments WHERE id = ?", (appointment_id,))
    appointment = cursor.fetchone()
    if appointment is None:
        return jsonify({"error": "Appointment not found"}), 404

    fields_to_update = []
    values_to_update = []

    if 'patient_id' in data:
        fields_to_update.append("patient_id = ?")
        values_to_update.append(data['patient_id'])
    if 'doctor_id' in data:
        fields_to_update.append("doctor_id = ?")
        values_to_update.append(data['doctor_id'])
    if 'appointment_date' in data:
        fields_to_update.append("appointment_date = ?")
        values_to_update.append(data['appointment_date'])
    if 'appointment_time' in data:
        fields_to_update.append("appointment_time = ?")
        values_to_update.append(data['appointment_time'])
    if 'status' in data:
        fields_to_update.append("status = ?")
        values_to_update.append(data['status'])
    if 'notes' in data:
        fields_to_update.append("notes = ?")
        values_to_update.append(data['notes'])

    if not fields_to_update:
        return jsonify({"error": "No valid fields provided for update"}), 400

    values_to_update.append(appointment_id)

    try:
        db.execute(
            f"UPDATE appointments SET {', '.join(fields_to_update)} WHERE id = ?",
            tuple(values_to_update)
        )
        db.commit()
        return jsonify({"message": "Appointment updated successfully"}), 200
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid patient_id or doctor_id, or other integrity constraint violated"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/appointments/<int:appointment_id>', methods=['DELETE'])
def delete_appointment(appointment_id):
    db = get_db()
    # Check if appointment exists
    cursor = db.execute("SELECT * FROM appointments WHERE id = ?", (appointment_id,))
    appointment = cursor.fetchone()
    if appointment is None:
        return jsonify({"error": "Appointment not found"}), 404

    try:
        db.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
        db.commit()
        return jsonify({"message": "Appointment deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Patient Endpoints ---
@app.route('/patients', methods=['POST'])
def create_patient():
    data = request.get_json()

    if not data or 'name' not in data:
        return jsonify({"error": "Missing required field: name"}), 400

    name = data['name']
    email = data.get('email') # Optional
    phone = data.get('phone') # Optional

    try:
        db = get_db()
        cursor = db.execute(
            "INSERT INTO patients (name, email, phone) VALUES (?, ?, ?)",
            (name, email, phone)
        )
        db.commit()
        new_patient_id = cursor.lastrowid
        return jsonify({"message": "Patient created successfully", "patient_id": new_patient_id}), 201
    except sqlite3.IntegrityError as e:
        # This typically happens if the email is not unique
        if 'UNIQUE constraint failed: patients.email' in str(e):
            return jsonify({"error": "Email already exists"}), 400
        return jsonify({"error": "Database integrity error: " + str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/patients', methods=['GET'])
def get_patients():
    try:
        db = get_db()
        cursor = db.execute("SELECT id, name, email, phone FROM patients")
        patients = [dict(row) for row in cursor.fetchall()]
        return jsonify(patients), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Doctor Endpoints ---
@app.route('/doctors', methods=['POST'])
def create_doctor():
    data = request.get_json()

    if not data or 'name' not in data:
        return jsonify({"error": "Missing required field: name"}), 400

    name = data['name']
    specialty = data.get('specialty') # Optional

    try:
        db = get_db()
        cursor = db.execute(
            "INSERT INTO doctors (name, specialty) VALUES (?, ?)",
            (name, specialty)
        )
        db.commit()
        new_doctor_id = cursor.lastrowid
        return jsonify({"message": "Doctor created successfully", "doctor_id": new_doctor_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/doctors', methods=['GET'])
def get_doctors():
    try:
        db = get_db()
        cursor = db.execute("SELECT id, name, specialty FROM doctors")
        doctors = [dict(row) for row in cursor.fetchall()]
        return jsonify(doctors), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Email Notification Placeholder ---
def send_email_notification(recipient_email, subject, body):
    """
    Placeholder function for sending email notifications.
    Currently, it prints the email details to the console.
    
    To integrate a real email service (e.g., SendGrid, Flask-Mail, smtplib):
    1. Install the necessary library (e.g., pip install sendgrid, pip install Flask-Mail).
    2. Configure the email service (e.g., API keys, SMTP server settings, verified sender).
    3. Import necessary modules (e.g., from sendgrid import SendGridAPIClient, from sendgrid.helpers.mail import Mail, import os for environment variables).
    4. Replace the print statements below with the actual email sending logic
       using the chosen library. For example, using SendGrid:
       
       # Assuming SENDGRID_API_KEY and FROM_EMAIL are set as environment variables
       # message = Mail(
       #     from_email=os.environ.get('FROM_EMAIL'),
       #     to_emails=recipient_email,
       #     subject=subject,
       #     html_content=body)
       # try:
       #     sg = SendGridAPIClient(os.environ.get('SENDGRID_API_KEY'))
       #     response = sg.send(message)
       #     print(f"Email sent! Status Code: {response.status_code}")
       # except Exception as e:
       #     print(f"Error sending email: {str(e)}")

    5. Ensure sensitive information like API keys are stored securely (e.g., environment variables).
    """
    print("\n--- Sending Email (Placeholder) ---")
    print(f"To: {recipient_email}")
    print(f"Subject: {subject}")
    print(f"Body:\n{body}")
    print("-----------------------------------\n")
    # Optionally, log to a file:
    # with open("emails.log", "a") as log_file:
    #     log_file.write(f"To: {recipient_email}\nSubject: {subject}\nBody:\n{body}\n---\n")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
