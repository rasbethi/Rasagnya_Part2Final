"""Database connection and query helpers for University Management System.

This module provides a clean interface for database operations using
parameterized SQL queries only.
"""

import sqlite3
from typing import List, Dict, Optional, Tuple, Any
from contextlib import contextmanager
import os


# Database file path relative to project root
DB_PATH = os.path.join(os.path.dirname(__file__), "data", "9_UniversityManagementSystem.db")


@contextmanager
def get_db_connection():
    """Context manager for database connections.
    
    Yields:
        sqlite3.Connection: Database connection object.
    
    Example:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Universities")
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Enable dict-like access to rows
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def fetch_all(query: str, params: Tuple = ()) -> List[Dict[str, Any]]:
    """Execute a SELECT query and return all results as a list of dictionaries.
    
    Args:
        query: SQL SELECT query with ? placeholders.
        params: Tuple of parameters to substitute for placeholders.
    
    Returns:
        List of dictionaries, one per row.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def fetch_one(query: str, params: Tuple = ()) -> Optional[Dict[str, Any]]:
    """Execute a SELECT query and return the first result as a dictionary.
    
    Args:
        query: SQL SELECT query with ? placeholders.
        params: Tuple of parameters to substitute for placeholders.
    
    Returns:
        Dictionary representing the first row, or None if no rows found.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None


def execute(query: str, params: Tuple = ()) -> int:
    """Execute an INSERT, UPDATE, or DELETE query.
    
    Args:
        query: SQL query with ? placeholders.
        params: Tuple of parameters to substitute for placeholders.
    
    Returns:
        Number of rows affected.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.rowcount


# Universities CRUD operations
def get_all_universities(search_term: Optional[str] = None, sort_by: str = "name", sort_order: str = "asc") -> List[Dict[str, Any]]:
    """Get all universities, optionally filtered by search term and sorted.
    
    Args:
        search_term: Optional search term to filter across all columns (name, location, 
                    founding_year, website, accreditation).
        sort_by: Column to sort by (default: "name"). Valid values: "university_id", "name", "location", "founding_year"
        sort_order: Sort order - "asc" or "desc" (default: "asc").
    
    Returns:
        List of university dictionaries.
    """
    # Validate and sanitize sort parameters
    valid_sort_columns = ["university_id", "name", "location", "founding_year"]
    if sort_by not in valid_sort_columns:
        sort_by = "name"
    sort_order = "DESC" if sort_order.lower() == "desc" else "ASC"
    
    if search_term:
        query = f"""
            SELECT * FROM Universities
            WHERE name LIKE ? 
               OR location LIKE ? 
               OR CAST(founding_year AS TEXT) LIKE ?
               OR website LIKE ?
               OR accreditation LIKE ?
            ORDER BY {sort_by} {sort_order}
        """
        pattern = f"%{search_term}%"
        return fetch_all(query, (pattern, pattern, pattern, pattern, pattern))
    else:
        query = f"SELECT * FROM Universities ORDER BY {sort_by} {sort_order}"
        return fetch_all(query)


def get_university_by_id(university_id: int) -> Optional[Dict[str, Any]]:
    """Get a single university by ID.
    
    Args:
        university_id: The university's ID.
    
    Returns:
        University dictionary or None if not found.
    """
    query = "SELECT * FROM Universities WHERE university_id = ?"
    return fetch_one(query, (university_id,))


def create_university(name: str, location: str, founding_year: int,
                     website: str, accreditation: str) -> int:
    """Create a new university.
    
    Args:
        name: University name.
        location: University location.
        founding_year: Year the university was founded.
        website: University website URL.
        accreditation: Accreditation information.
    
    Returns:
        The ID of the newly created university.
    """
    query = """
        INSERT INTO Universities (name, location, founding_year, website, accreditation)
        VALUES (?, ?, ?, ?, ?)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (name, location, founding_year, website, accreditation))
        return cursor.lastrowid


def update_university(university_id: int, name: str, location: str,
                     founding_year: int, website: str, accreditation: str) -> int:
    """Update an existing university.
    
    Args:
        university_id: The university's ID.
        name: University name.
        location: University location.
        founding_year: Year the university was founded.
        website: University website URL.
        accreditation: Accreditation information.
    
    Returns:
        Number of rows updated.
    """
    query = """
        UPDATE Universities
        SET name = ?, location = ?, founding_year = ?, website = ?, accreditation = ?
        WHERE university_id = ?
    """
    return execute(query, (name, location, founding_year, website, accreditation, university_id))


def delete_university(university_id: int) -> int:
    """Delete a university by ID.
    
    Args:
        university_id: The university's ID.
    
    Returns:
        Number of rows deleted.
    """
    query = "DELETE FROM Universities WHERE university_id = ?"
    return execute(query, (university_id,))


def count_students_by_university(university_id: int) -> int:
    """Count how many students belong to a university.
    
    Args:
        university_id: The university's ID.
    
    Returns:
        Number of students enrolled at this university.
    """
    query = "SELECT COUNT(*) as count FROM Students WHERE university_id = ?"
    result = fetch_one(query, (university_id,))
    return result["count"] if result else 0


# Students CRUD operations
def get_all_students(search_term: Optional[str] = None, sort_by: str = "last_name", sort_order: str = "asc") -> List[Dict[str, Any]]:
    """Get all students with their university names, optionally filtered by search term and sorted.
    
    Args:
        search_term: Optional search term to filter across all columns (first_name, last_name, 
                    major, graduation_year, university_name).
        sort_by: Column to sort by (default: "last_name"). Valid values: "student_id", "first_name", "last_name", "major", "graduation_year"
        sort_order: Sort order - "asc" or "desc" (default: "asc").
    
    Returns:
        List of student dictionaries with university name included.
    """
    # Validate and sanitize sort parameters
    valid_sort_columns = ["student_id", "first_name", "last_name", "major", "graduation_year"]
    if sort_by not in valid_sort_columns:
        sort_by = "last_name"
    sort_order = "DESC" if sort_order.lower() == "desc" else "ASC"
    
    # Map sort_by to table alias if needed
    sort_column = f"s.{sort_by}" if sort_by in ["student_id", "first_name", "last_name", "major", "graduation_year"] else sort_by
    
    if search_term:
        query = f"""
            SELECT s.*, u.name as university_name
            FROM Students s
            LEFT JOIN Universities u ON s.university_id = u.university_id
            WHERE s.first_name LIKE ? 
               OR s.last_name LIKE ? 
               OR s.major LIKE ?
               OR CAST(s.graduation_year AS TEXT) LIKE ?
               OR u.name LIKE ?
            ORDER BY {sort_column} {sort_order}
        """
        pattern = f"%{search_term}%"
        return fetch_all(query, (pattern, pattern, pattern, pattern, pattern))
    else:
        query = f"""
            SELECT s.*, u.name as university_name
            FROM Students s
            LEFT JOIN Universities u ON s.university_id = u.university_id
            ORDER BY {sort_column} {sort_order}
        """
        return fetch_all(query)


def get_student_by_id(student_id: int) -> Optional[Dict[str, Any]]:
    """Get a single student by ID with university name.
    
    Args:
        student_id: The student's ID.
    
    Returns:
        Student dictionary with university_name or None if not found.
    """
    query = """
        SELECT s.*, u.name as university_name
        FROM Students s
        LEFT JOIN Universities u ON s.university_id = u.university_id
        WHERE s.student_id = ?
    """
    return fetch_one(query, (student_id,))


def create_student(first_name: str, last_name: str, major: str,
                  graduation_year: int, university_id: int) -> int:
    """Create a new student.
    
    Args:
        first_name: Student's first name.
        last_name: Student's last name.
        major: Student's major.
        graduation_year: Expected graduation year.
        university_id: ID of the university the student attends.
    
    Returns:
        The ID of the newly created student.
    """
    query = """
        INSERT INTO Students (first_name, last_name, major, graduation_year, university_id)
        VALUES (?, ?, ?, ?, ?)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (first_name, last_name, major, graduation_year, university_id))
        return cursor.lastrowid


def update_student(student_id: int, first_name: str, last_name: str,
                  major: str, graduation_year: int, university_id: int) -> int:
    """Update an existing student.
    
    Args:
        student_id: The student's ID.
        first_name: Student's first name.
        last_name: Student's last name.
        major: Student's major.
        graduation_year: Expected graduation year.
        university_id: ID of the university the student attends.
    
    Returns:
        Number of rows updated.
    """
    query = """
        UPDATE Students
        SET first_name = ?, last_name = ?, major = ?, graduation_year = ?, university_id = ?
        WHERE student_id = ?
    """
    return execute(query, (first_name, last_name, major, graduation_year, university_id, student_id))


def delete_student(student_id: int) -> int:
    """Delete a student by ID.
    
    Args:
        student_id: The student's ID.
    
    Returns:
        Number of rows deleted.
    """
    query = "DELETE FROM Students WHERE student_id = ?"
    return execute(query, (student_id,))

