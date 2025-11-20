"""Flask application for University Management System.

This app provides full CRUD operations for Universities and Students
with server-side validation and search functionality.
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session
import db
import validation

app = Flask(__name__)
app.secret_key = "university-management-system-secret-key-2024"


@app.route("/")
def index():
    """Home page."""
    return render_template("index.html")


@app.route("/universities")
def universities_list():
    """Display list of all universities with optional search and sorting."""
    search_term = request.args.get("search", "").strip()
    sort_by = request.args.get("sort_by", "name")
    sort_order = request.args.get("sort_order", "asc")
    
    try:
        universities = db.get_all_universities(search_term, sort_by, sort_order)
    except Exception as e:
        flash(f"Error loading universities: {str(e)}", "error")
        universities = []
    
    return render_template("universities_list.html", 
                         universities=universities, 
                         search_term=search_term,
                         sort_by=sort_by,
                         sort_order=sort_order)


@app.route("/universities/create", methods=["GET", "POST"])
def university_create():
    """Create a new university."""
    if request.method == "POST":
        form_data = request.form.to_dict()
        
        # Validate data
        is_valid, errors = validation.validate_university_data(form_data)
        
        if not is_valid:
            return render_template("universities_form.html", 
                                 form_data=form_data, 
                                 errors=errors,
                                 action="Create")
        
        try:
            db.create_university(
                name=form_data["name"].strip(),
                location=form_data["location"].strip(),
                founding_year=int(form_data["founding_year"]),
                website=form_data.get("website", "").strip(),
                accreditation=form_data.get("accreditation", "").strip()
            )
            flash("University created successfully!", "success")
            return redirect(url_for("universities_list"))
        except Exception as e:
            flash(f"Error creating university: {str(e)}", "error")
            return render_template("universities_form.html",
                                 form_data=form_data,
                                 errors={"general": "An error occurred while creating the university."},
                                 action="Create")
    
    return render_template("universities_form.html", form_data={}, errors={}, action="Create")


@app.route("/universities/<int:university_id>/edit", methods=["GET", "POST"])
def university_edit(university_id):
    """Edit an existing university."""
    university = db.get_university_by_id(university_id)
    
    if not university:
        flash("University not found.", "error")
        return redirect(url_for("universities_list"))
    
    if request.method == "POST":
        form_data = request.form.to_dict()
        
        # Validate data
        is_valid, errors = validation.validate_university_data(form_data)
        
        if not is_valid:
            return render_template("universities_form.html",
                                 form_data=form_data,
                                 errors=errors,
                                 university_id=university_id,
                                 action="Update")
        
        try:
            rows_updated = db.update_university(
                university_id=university_id,
                name=form_data["name"].strip(),
                location=form_data["location"].strip(),
                founding_year=int(form_data["founding_year"]),
                website=form_data.get("website", "").strip(),
                accreditation=form_data.get("accreditation", "").strip()
            )
            
            if rows_updated > 0:
                flash("University updated successfully!", "success")
            else:
                flash("No changes were made.", "info")
            
            return redirect(url_for("universities_list"))
        except Exception as e:
            flash(f"Error updating university: {str(e)}", "error")
            return render_template("universities_form.html",
                                 form_data=form_data,
                                 errors={"general": "An error occurred while updating the university."},
                                 university_id=university_id,
                                 action="Update")
    
    # Pre-populate form with existing data
    form_data = {
        "name": university["name"],
        "location": university["location"],
        "founding_year": university["founding_year"],
        "website": university["website"] or "",
        "accreditation": university["accreditation"] or ""
    }
    
    return render_template("universities_form.html",
                         form_data=form_data,
                         errors={},
                         university_id=university_id,
                         action="Update")


@app.route("/universities/<int:university_id>/delete", methods=["GET", "POST"])
def university_delete(university_id):
    """Delete a university with confirmation."""
    university = db.get_university_by_id(university_id)
    
    if not university:
        flash("University not found.", "error")
        return redirect(url_for("universities_list"))
    
    if request.method == "POST":
        # Check if deletion is allowed (business rule)
        can_delete, error_message = validation.can_delete_university(university_id)
        
        if not can_delete:
            flash(error_message, "error")
            return redirect(url_for("universities_list"))
        
        try:
            rows_deleted = db.delete_university(university_id)
            if rows_deleted > 0:
                flash("University deleted successfully!", "success")
            else:
                flash("University was not deleted.", "error")
        except Exception as e:
            flash(f"Error deleting university: {str(e)}", "error")
        
        return redirect(url_for("universities_list"))
    
    return render_template("delete_confirm.html",
                         item_name=university["name"],
                         item_type="university",
                         cancel_url=url_for("universities_list"))


@app.route("/students")
def students_list():
    """Display list of all students with optional search and sorting."""
    search_term = request.args.get("search", "").strip()
    sort_by = request.args.get("sort_by", "last_name")
    sort_order = request.args.get("sort_order", "asc")
    
    try:
        students = db.get_all_students(search_term, sort_by, sort_order)
    except Exception as e:
        flash(f"Error loading students: {str(e)}", "error")
        students = []
    
    return render_template("students_list.html", 
                         students=students, 
                         search_term=search_term,
                         sort_by=sort_by,
                         sort_order=sort_order)


@app.route("/students/create", methods=["GET", "POST"])
def student_create():
    """Create a new student."""
    # Get list of universities for dropdown
    try:
        universities = db.get_all_universities()
    except Exception as e:
        flash(f"Error loading universities: {str(e)}", "error")
        universities = []
    
    if request.method == "POST":
        form_data = request.form.to_dict()
        
        # Validate data
        is_valid, errors = validation.validate_student_data(form_data)
        
        if not is_valid:
            return render_template("students_form.html",
                                 form_data=form_data,
                                 errors=errors,
                                 universities=universities,
                                 action="Create")
        
        try:
            db.create_student(
                first_name=form_data["first_name"].strip(),
                last_name=form_data["last_name"].strip(),
                major=form_data["major"].strip(),
                graduation_year=int(form_data["graduation_year"]),
                university_id=int(form_data["university_id"])
            )
            flash("Student created successfully!", "success")
            return redirect(url_for("students_list"))
        except Exception as e:
            flash(f"Error creating student: {str(e)}", "error")
            return render_template("students_form.html",
                                 form_data=form_data,
                                 errors={"general": "An error occurred while creating the student."},
                                 universities=universities,
                                 action="Create")
    
    return render_template("students_form.html",
                         form_data={},
                         errors={},
                         universities=universities,
                         action="Create")


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def student_edit(student_id):
    """Edit an existing student."""
    student = db.get_student_by_id(student_id)
    
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("students_list"))
    
    # Get list of universities for dropdown
    try:
        universities = db.get_all_universities()
    except Exception as e:
        flash(f"Error loading universities: {str(e)}", "error")
        universities = []
    
    if request.method == "POST":
        form_data = request.form.to_dict()
        
        # Validate data
        is_valid, errors = validation.validate_student_data(form_data)
        
        if not is_valid:
            return render_template("students_form.html",
                                 form_data=form_data,
                                 errors=errors,
                                 universities=universities,
                                 student_id=student_id,
                                 action="Update")
        
        try:
            rows_updated = db.update_student(
                student_id=student_id,
                first_name=form_data["first_name"].strip(),
                last_name=form_data["last_name"].strip(),
                major=form_data["major"].strip(),
                graduation_year=int(form_data["graduation_year"]),
                university_id=int(form_data["university_id"])
            )
            
            if rows_updated > 0:
                flash("Student updated successfully!", "success")
            else:
                flash("No changes were made.", "info")
            
            return redirect(url_for("students_list"))
        except Exception as e:
            flash(f"Error updating student: {str(e)}", "error")
            return render_template("students_form.html",
                                 form_data=form_data,
                                 errors={"general": "An error occurred while updating the student."},
                                 universities=universities,
                                 student_id=student_id,
                                 action="Update")
    
    # Pre-populate form with existing data
    form_data = {
        "first_name": student["first_name"],
        "last_name": student["last_name"],
        "major": student["major"],
        "graduation_year": student["graduation_year"],
        "university_id": student["university_id"]
    }
    
    return render_template("students_form.html",
                         form_data=form_data,
                         errors={},
                         universities=universities,
                         student_id=student_id,
                         action="Update")


@app.route("/students/<int:student_id>/delete", methods=["GET", "POST"])
def student_delete(student_id):
    """Delete a student with confirmation."""
    student = db.get_student_by_id(student_id)
    
    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("students_list"))
    
    if request.method == "POST":
        try:
            rows_deleted = db.delete_student(student_id)
            if rows_deleted > 0:
                flash("Student deleted successfully!", "success")
            else:
                flash("Student was not deleted.", "error")
        except Exception as e:
            flash(f"Error deleting student: {str(e)}", "error")
        
        return redirect(url_for("students_list"))
    
    student_name = f"{student['first_name']} {student['last_name']}"
    return render_template("delete_confirm.html",
                         item_name=student_name,
                         item_type="student",
                         cancel_url=url_for("students_list"))


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return render_template("error.html", message="Page not found."), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return render_template("error.html", message="An internal server error occurred."), 500


if __name__ == "__main__":
    app.run(debug=True)

