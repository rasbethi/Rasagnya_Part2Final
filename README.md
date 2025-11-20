# EduFlow Pro 🎓

A Flask web application providing full CRUD operations for Universities and Students with server-side validation, comprehensive search functionality, and a modern teal & white themed UI.

## Routes

**Home**: `GET /` - Displays the home page with welcome message and navigation cards.

**Universities**:
- `GET /universities` - List all universities with search (`?search=`) and sorting (`?sort_by=university_id&sort_order=asc`) support
- `GET/POST /universities/create` - Create a new university with form validation
- `GET/POST /universities/<id>/edit` - Edit an existing university
- `GET/POST /universities/<id>/delete` - Delete university with confirmation (prevents deletion if students are enrolled)

**Students**:
- `GET /students` - List all students with their university names, search (`?search=`) and sorting (`?sort_by=student_id&sort_order=asc`) support
- `GET/POST /students/create` - Create a new student linked to a university
- `GET/POST /students/<id>/edit` - Edit an existing student
- `GET/POST /students/<id>/delete` - Delete student with confirmation

## Run Instructions

1. Ensure the SQLite database file `9_UniversityManagementSystem.db` is located in the `data/` directory.

2. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set the Flask app environment variable (optional):
   ```bash
   export FLASK_APP=app.py
   ```

5. Run the application:
   ```bash
   flask run
   ```
   Or alternatively: `python app.py`

6. Open your browser and navigate to `http://127.0.0.1:5000`

## Testing

Run pytest tests to verify validation and business rules:
```bash
pytest tests/
```

The test suite includes tests for university deletion prevention (business rule) and validation functions for year ranges and input validation. All SQL queries use parameterized statements for security protection.
