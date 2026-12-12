import os
from flask import Flask, flash, redirect, render_template, request, url_for
import db_manager

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(ROOT_DIR, "templates"),
    static_folder=os.path.join(ROOT_DIR, "static"),
    instance_path=os.path.join(ROOT_DIR, "instance"),
)
app.secret_key = "officehours-uqu-waterfall-key"

db_manager.init_database()


@app.route("/")
def faculty_directory():
    faculty_list = db_manager.list_faculty()
    return render_template("faculty.html", active_page="faculty", faculty_list=faculty_list)


@app.route("/faculty/add", methods=["POST"])
def add_faculty():
    full_name = request.form.get("full_name", "").strip()
    department = request.form.get("department", "").strip()
    office_room = request.form.get("office_room", "").strip()
    office_hours = request.form.get("office_hours", "").strip()

    if not all([full_name, department, office_room, office_hours]):
        flash("Please fill in all faculty fields before saving.", "error")
    else:
        db_manager.add_faculty(full_name, department, office_room, office_hours)
        flash(f"Added {full_name} to the faculty directory.", "success")
    return redirect(url_for("faculty_directory"))


@app.route("/faculty/<int:faculty_id>/delete", methods=["POST"])
def delete_faculty(faculty_id):
    db_manager.delete_faculty(faculty_id)
    flash("Faculty member removed from directory.", "success")
    return redirect(url_for("faculty_directory"))


@app.route("/book", methods=["GET", "POST"])
def book_appointment():
    faculty_list = db_manager.list_faculty()
    selected_faculty = request.args.get("faculty_id", "")

    if request.method == "POST":
        faculty_id = request.form.get("faculty_id", "").strip()
        student_name = request.form.get("student_name", "").strip()
        student_id = request.form.get("student_id", "").strip()
        appointment_date = request.form.get("appointment_date", "").strip()
        time_slot = request.form.get("time_slot", "").strip()
        purpose = request.form.get("purpose", "").strip()

        if not all([faculty_id, student_name, student_id, appointment_date, time_slot, purpose]):
            flash("Please complete all booking fields.", "error")
            return render_template(
                "book.html",
                active_page="book",
                faculty_list=faculty_list,
                selected_faculty=faculty_id,
            )

        db_manager.create_appointment(
            faculty_id, student_name, student_id, appointment_date, time_slot, purpose
        )
        flash("Appointment request submitted successfully!", "success")
        return redirect(url_for("manage_bookings"))

    return render_template(
        "book.html",
        active_page="book",
        faculty_list=faculty_list,
        selected_faculty=selected_faculty,
    )


@app.route("/bookings")
def manage_bookings():
    status_filter = request.args.get("status", "").strip()
    search_query = request.args.get("q", "").strip()
    appointments = db_manager.list_appointments(status_filter, search_query)
    stats = db_manager.get_booking_stats()
    return render_template(
        "bookings.html",
        active_page="bookings",
        appointments=appointments,
        stats=stats,
        status_filter=status_filter,
        search_query=search_query,
        statuses=db_manager.VALID_STATUSES,
    )


@app.route("/bookings/<int:booking_id>/status", methods=["POST"])
def update_status(booking_id):
    new_status = request.form.get("status", "").strip()
    db_manager.update_appointment_status(booking_id, new_status)
    flash(f"Booking status updated to {new_status}.", "success")
    return redirect(url_for("manage_bookings"))


@app.route("/bookings/<int:booking_id>/delete", methods=["POST"])
def delete_booking(booking_id):
    db_manager.delete_appointment(booking_id)
    flash("Appointment record deleted.", "success")
    return redirect(url_for("manage_bookings"))


if __name__ == "__main__":
    print("OfficeHours running at http://127.0.0.1:5002")
    app.run(host="127.0.0.1", port=5002, debug=False)