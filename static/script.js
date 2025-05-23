const API_URL = 'http://localhost:5000'; // Assuming Flask runs on port 5000

document.addEventListener('DOMContentLoaded', () => {
    loadAppointments();
    loadDoctors();
    loadPatients();

    const bookAppointmentForm = document.getElementById('book-appointment-form');
    bookAppointmentForm.addEventListener('submit', handleBookAppointment);

    const addDoctorForm = document.getElementById('add-doctor-form');
    addDoctorForm.addEventListener('submit', handleAddDoctor);

    const patientSelect = document.getElementById('patient-select');
    patientSelect.addEventListener('change', handlePatientSelectionChange);
});

async function fetchData(endpoint, options = {}) {
    const url = `${API_URL}${endpoint}`;
    try {
        const response = await fetch(url, options);
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ error: response.statusText }));
            throw new Error(`API Error (${response.status}): ${errorData.error || 'Unknown error'}`);
        }
        return response.json();
    } catch (error) {
        console.error(`Error fetching ${url}:`, error);
        throw error; // Re-throw to be caught by caller
    }
}

// --- Appointments ---
async function loadAppointments() {
    const tbody = document.getElementById('appointments-tbody');
    const loadingMessage = document.getElementById('appointments-loading-message');
    tbody.innerHTML = ''; // Clear existing rows
    loadingMessage.textContent = 'Loading appointments...';
    loadingMessage.style.display = 'block';

    try {
        const appointments = await fetchData('/appointments');
        if (appointments.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" style="text-align:center;">No appointments found.</td></tr>';
        } else {
            appointments.forEach(app => {
                const row = tbody.insertRow();
                row.insertCell().textContent = app.id;
                row.insertCell().textContent = app.patient_name;
                row.insertCell().textContent = app.doctor_name;
                row.insertCell().textContent = app.appointment_date;
                row.insertCell().textContent = app.appointment_time;
                row.insertCell().textContent = app.status;
                row.insertCell().textContent = app.notes || '';
                
                const actionsCell = row.insertCell();
                // Add Edit/Delete buttons later if time permits
                actionsCell.innerHTML = `<button class="action-btn edit-btn" onclick="editAppointment(${app.id})">Edit</button>
                                         <button class="action-btn delete-btn" onclick="deleteAppointment(${app.id})">Delete</button>`;
            });
        }
        loadingMessage.style.display = 'none';
    } catch (error) {
        tbody.innerHTML = `<tr><td colspan="8" style="text-align:center;">Error loading appointments: ${error.message}</td></tr>`;
        loadingMessage.style.display = 'none';
    }
}

// --- Doctors ---
async function loadDoctors() {
    const doctorSelect = document.getElementById('doctor-select');
    const doctorsList = document.getElementById('doctors-list');
    const doctorsLoadingMsg = document.getElementById('doctors-loading-message');

    doctorSelect.innerHTML = '<option value="">Loading Doctors...</option>';
    doctorsList.innerHTML = '';
    doctorsLoadingMsg.textContent = 'Loading doctors...';
    doctorsLoadingMsg.style.display = 'block';


    try {
        const doctors = await fetchData('/doctors');
        doctorSelect.innerHTML = '<option value="">Select a Doctor</option>'; // Default option
        if (doctors.length === 0) {
            doctorSelect.innerHTML = '<option value="">No doctors available</option>';
            doctorsList.innerHTML = '<li>No doctors found. Add one using the form above.</li>';
        } else {
            doctors.forEach(doc => {
                const option = new Option(`${doc.name} (${doc.specialty || 'N/A'})`, doc.id);
                doctorSelect.add(option);

                const listItem = document.createElement('li');
                listItem.textContent = `${doc.name} - Specialty: ${doc.specialty || 'General'}`;
                doctorsList.appendChild(listItem);
            });
        }
        doctorsLoadingMsg.style.display = 'none';
    } catch (error) {
        doctorSelect.innerHTML = `<option value="">Error loading doctors</option>`;
        doctorsList.innerHTML = `<li>Error loading doctors: ${error.message}</li>`;
        doctorsLoadingMsg.style.display = 'none';
    }
}

async function handleAddDoctor(event) {
    event.preventDefault();
    const form = event.target;
    const doctorMessage = document.getElementById('doctor-message');
    doctorMessage.textContent = '';

    const name = form.name.value;
    const specialty = form.specialty.value;

    try {
        await fetchData('/doctors', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, specialty }),
        });
        doctorMessage.textContent = 'Doctor added successfully!';
        doctorMessage.style.color = 'green';
        form.reset();
        loadDoctors(); // Refresh doctor list and dropdown
    } catch (error) {
        doctorMessage.textContent = `Error adding doctor: ${error.message}`;
        doctorMessage.style.color = 'red';
    }
}

// --- Patients ---
async function loadPatients() {
    const patientSelect = document.getElementById('patient-select');
    patientSelect.innerHTML = '<option value="">Loading Patients...</option>';
    try {
        const patients = await fetchData('/patients');
        patientSelect.innerHTML = '<option value="">Select a Patient</option>';
        patients.forEach(pat => {
            const option = new Option(`${pat.name} (${pat.email || pat.phone || 'No contact'})`, pat.id);
            patientSelect.add(option);
        });
        patientSelect.add(new Option('-- Add New Patient --', 'new'));
    } catch (error) {
        patientSelect.innerHTML = `<option value="">Error loading patients</option>`;
        patientSelect.add(new Option('-- Add New Patient --', 'new')); // Still allow adding new
    }
}

function handlePatientSelectionChange(event) {
    const newPatientFields = document.getElementById('new-patient-fields');
    if (event.target.value === 'new') {
        newPatientFields.style.display = 'block';
        document.getElementById('new-patient-name').required = true;
    } else {
        newPatientFields.style.display = 'none';
        document.getElementById('new-patient-name').required = false;
    }
}

// --- Book Appointment ---
async function handleBookAppointment(event) {
    event.preventDefault();
    const form = event.target;
    const bookingMessage = document.getElementById('booking-message');
    bookingMessage.textContent = '';

    let patientId = form.patient_id.value;

    try {
        // If 'new patient' is selected
        if (patientId === 'new') {
            const newPatientName = form.new_patient_name.value;
            const newPatientEmail = form.new_patient_email.value;
            const newPatientPhone = form.new_patient_phone.value;

            if (!newPatientName) {
                bookingMessage.textContent = 'New patient name is required.';
                bookingMessage.style.color = 'red';
                return;
            }
            
            bookingMessage.textContent = 'Creating new patient...';
            const newPatient = await fetchData('/patients', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    name: newPatientName, 
                    email: newPatientEmail, 
                    phone: newPatientPhone 
                }),
            });
            patientId = newPatient.patient_id;
            await loadPatients(); // Refresh patient list
            form.patient_id.value = patientId; // Select the newly added patient
            document.getElementById('new-patient-fields').style.display = 'none'; // Hide new patient fields
        }

        const appointmentData = {
            patient_id: parseInt(patientId),
            doctor_id: parseInt(form.doctor_id.value),
            appointment_date: form.appointment_date.value,
            appointment_time: form.appointment_time.value,
            notes: form.notes.value,
        };

        bookingMessage.textContent = 'Booking appointment...';
        await fetchData('/appointments', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(appointmentData),
        });

        bookingMessage.textContent = 'Appointment booked successfully!';
        bookingMessage.style.color = 'green';
        form.reset();
        document.getElementById('patient-select').value = ''; // Reset select
        loadAppointments(); // Refresh the appointments list
    } catch (error) {
        bookingMessage.textContent = `Error booking appointment: ${error.message}`;
        bookingMessage.style.color = 'red';
    }
}

// Placeholder for Edit/Delete functions - to be implemented if time allows
async function editAppointment(appointmentId) {
    // For now, just a placeholder.
    // A real implementation would likely populate the booking form with existing data
    // and change the submit handler to make a PUT request.
    alert(`Edit functionality for appointment ID ${appointmentId} is not fully implemented yet.\nIn a full app, this could open a modal or repopulate the form for editing.`);
    
    // Example: Fetch appointment details and populate form
    // try {
    //     const app = await fetchData(`/appointments/${appointmentId}`);
    //     // Populate form fields here...
    //     // Change form button to "Update Appointment"
    //     // Change form submit handler or add a new one for PUT request
    // } catch (error) {
    //     alert(`Error fetching appointment details: ${error.message}`);
    // }
}

async function deleteAppointment(appointmentId) {
    const confirmation = confirm(`Are you sure you want to delete appointment ID ${appointmentId}?`);
    if (!confirmation) {
        return;
    }

    const loadingMessage = document.getElementById('appointments-loading-message');
    loadingMessage.textContent = `Deleting appointment ${appointmentId}...`;
    loadingMessage.style.display = 'block';

    try {
        await fetchData(`/appointments/${appointmentId}`, { method: 'DELETE' });
        loadingMessage.textContent = 'Appointment deleted successfully.';
        setTimeout(() => { loadingMessage.style.display = 'none'; }, 2000);
        loadAppointments(); // Refresh list
    } catch (error) {
        loadingMessage.textContent = `Error deleting appointment: ${error.message}`;
        // Keep message displayed for a bit longer if error
        setTimeout(() => { loadingMessage.style.display = 'none'; }, 4000);
    }
}

// Initialize new patient fields correctly on load
document.addEventListener('DOMContentLoaded', () => {
    // ... other initializations
    handlePatientSelectionChange({ target: document.getElementById('patient-select') });
});
