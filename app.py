# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_connection
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "some_secret_key_for_flask_sessions"


@app.route("/")
def home():
    return redirect(url_for("list_patients"))


# ---------------------------
# PATIENT LIST & DETAIL PAGE
# ---------------------------

@app.route("/patients")
def list_patients():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT PatientID AS patient_id,
               CONCAT(FirstName, ' ', LastName) AS full_name,
               DOB AS dob,
               Phone AS phone
        FROM patient
        ORDER BY FirstName, LastName;
    """)
    patients = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("patients.html", patients=patients)


@app.route("/patients/<int:patient_id>")
def patient_detail(patient_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Patient basic info
    cursor.execute("""
        SELECT PatientID AS patient_id,
               CONCAT(FirstName, ' ', LastName) AS full_name,
               DOB AS dob,
               Phone AS phone,
               Email AS email,
               Address AS address
        FROM patient
        WHERE PatientID = %s;
    """, (patient_id,))
    patient = cursor.fetchone()

    # Get insurance info if exists
    if patient:
        cursor.execute("""
            SELECT i.InsuranceID, i.ProviderName
            FROM patientinsurance pi
            JOIN insurance i ON pi.InsuranceID = i.InsuranceID
            WHERE pi.PatientID = %s
            AND (pi.EffectiveTo IS NULL OR pi.EffectiveTo >= CURDATE())
            ORDER BY pi.EffectiveFrom DESC
            LIMIT 1;
        """, (patient_id,))
        insurance = cursor.fetchone()
        if insurance:
            patient['insurance_id'] = insurance['InsuranceID']
            patient['insurance_provider'] = insurance['ProviderName']
        else:
            patient['insurance_id'] = None
            patient['insurance_provider'] = None

    # Patient prescriptions (join with doctor)
    cursor.execute("""
        SELECT p.PrescriptionID AS prescription_id,
               p.IssuedAt AS issue_date,
               CONCAT(d.FirstName, ' ', d.LastName) AS doctor_name,
               d.Specialty AS specialization
        FROM prescription p
        JOIN doctor d ON p.DoctorID = d.DoctorID
        WHERE p.PatientID = %s
        ORDER BY p.IssuedAt DESC;
    """, (patient_id,))
    prescriptions = cursor.fetchall()

    cursor.close()
    conn.close()

    if not patient:
        flash("Patient not found.", "danger")
        return redirect(url_for("list_patients"))

    return render_template(
        "patient_detail.html",
        patient=patient,
        prescriptions=prescriptions
    )


# ---------------------------
# ADD PRESCRIPTION
# ---------------------------

@app.route("/prescriptions/add", methods=["GET", "POST"])
def add_prescription():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # For dropdowns: load all patients, doctors, meds
    cursor.execute("""
        SELECT PatientID AS patient_id,
               CONCAT(FirstName, ' ', LastName) AS full_name
        FROM patient
        ORDER BY FirstName, LastName;
    """)
    patients = cursor.fetchall()

    cursor.execute("""
        SELECT DoctorID AS doctor_id,
               CONCAT(FirstName, ' ', LastName) AS full_name
        FROM doctor
        ORDER BY FirstName, LastName;
    """)
    doctors = cursor.fetchall()

    cursor.execute("""
        SELECT MedicationID AS medication_id,
               CONCAT(MedName, ' (', Form, ' ', COALESCE(Strength, ''), ')') AS label
        FROM medication
        ORDER BY MedName;
    """)
    medications = cursor.fetchall()

    if request.method == "POST":
        patient_id = request.form.get("patient_id")
        doctor_id = request.form.get("doctor_id")
        medication_id = request.form.get("medication_id")
        quantity = request.form.get("quantity")
        dosage_instructions = request.form.get("dosage_instructions")
        notes = request.form.get("notes")
        issue_date = request.form.get("issue_date")

        if not issue_date:
            issue_date = date.today().isoformat()

        try:
            # Insert into Prescription
            # Note: The prescription table doesn't have a notes field, and IssuedAt is datetime
            issued_at = datetime.now()
            if issue_date:
                try:
                    issued_at = datetime.strptime(issue_date, '%Y-%m-%d')
                except:
                    pass

            cursor.execute("""
                INSERT INTO prescription (PatientID, DoctorID, IssuedAt)
                VALUES (%s, %s, %s);
            """, (patient_id, doctor_id, issued_at))
            prescription_id = cursor.lastrowid

            # Note: PrescriptionItem table doesn't exist in the schema
            # For now, we'll just create the prescription without medication details
            # You may need to create a prescriptionitem table or use dispense/dispenseitem tables
            # For this fix, we'll skip the medication insertion and show a warning

            conn.commit()
            flash("Prescription added successfully. Note: Medication details not stored (PrescriptionItem table missing).", "success")
            return redirect(url_for("patient_detail", patient_id=patient_id))
        except Exception as e:
            conn.rollback()
            flash(f"Error adding prescription: {e}", "danger")

    cursor.close()
    conn.close()

    return render_template(
        "add_prescription.html",
        patients=patients,
        doctors=doctors,
        medications=medications
    )


# ---------------------------
# REPORTS
# ---------------------------

@app.route("/reports")
def reports():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Report 1: Top 5 most prescribed medications
    # Using dispenseitem since PrescriptionItem doesn't exist
    cursor.execute("""
        SELECT m.MedName AS generic_name,
               m.Form AS form,
               m.Strength AS strength,
               COUNT(*) AS times_prescribed
        FROM dispenseitem di
        JOIN medication m ON di.MedicationID = m.MedicationID
        JOIN dispense d ON di.DispenseID = d.DispenseID
        JOIN prescription p ON d.PrescriptionID = p.PrescriptionID
        GROUP BY m.MedicationID, m.MedName, m.Form, m.Strength
        ORDER BY times_prescribed DESC
        LIMIT 5;
    """)
    top_meds = cursor.fetchall()

    # Report 2: Doctor workload (number of prescriptions per doctor)
    cursor.execute("""
        SELECT CONCAT(d.FirstName, ' ', d.LastName) AS doctor_name,
               d.Specialty AS specialization,
               COUNT(p.PrescriptionID) AS prescription_count
        FROM doctor d
        LEFT JOIN prescription p ON d.DoctorID = p.DoctorID
        GROUP BY d.DoctorID, d.FirstName, d.LastName, d.Specialty
        ORDER BY prescription_count DESC;
    """)
    doctor_workload = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("reports.html", top_meds=top_meds, doctor_workload=doctor_workload)


if __name__ == "__main__":
    app.run(debug=True)
