"""Server-side validation and business rules.

This module provides validation functions for universities and students,
including business rules that must be enforced at the server level.
"""

from typing import Dict, Optional, Tuple
from datetime import datetime
import re
import db


# Year validation constants
MIN_FOUNDING_YEAR = 1000
CURRENT_YEAR = datetime.now().year
GRADUATION_YEAR_MIN_OFFSET = -10  # Allow up to 10 years in the past
GRADUATION_YEAR_MAX_OFFSET = 20   # Allow up to 20 years in the future


def validate_university_data(form_data: Dict) -> Tuple[bool, Dict[str, str]]:
    """Validate university form data.
    
    Args:
        form_data: Dictionary containing form fields (name, location, founding_year, website, accreditation).
    
    Returns:
        Tuple of (is_valid, errors_dict). If is_valid is True, errors_dict is empty.
        If is_valid is False, errors_dict contains field names mapped to error messages.
    """
    errors = {}
    
    # Validate name (required, strictly string)
    name = form_data.get("name", "").strip()
    if not name:
        errors["name"] = "Name is required."
    elif not isinstance(name, str):
        errors["name"] = "Name must be a text string."
    elif not re.match(r'^[a-zA-Z\s\-\'\.&,()]+$', name):
        errors["name"] = "Name must contain only letters, spaces, and common punctuation (hyphens, apostrophes, periods, commas, parentheses, ampersands)."
    elif len(name) > 200:
        errors["name"] = "Name must be 200 characters or less."
    
    # Validate location (required)
    location = form_data.get("location", "").strip()
    if not location:
        errors["location"] = "Location is required."
    elif len(location) > 200:
        errors["location"] = "Location must be 200 characters or less."
    
    # Validate founding_year
    founding_year_str = form_data.get("founding_year", "").strip()
    if not founding_year_str:
        errors["founding_year"] = "Founding year is required."
    else:
        try:
            founding_year = int(founding_year_str)
            if founding_year < MIN_FOUNDING_YEAR:
                errors["founding_year"] = f"Founding year must be {MIN_FOUNDING_YEAR} or later."
            elif founding_year > CURRENT_YEAR:
                errors["founding_year"] = f"Founding year cannot be in the future (max: {CURRENT_YEAR})."
        except ValueError:
            errors["founding_year"] = "Founding year must be a valid number."
    
    # Validate website (optional, but if provided should be a valid URL format)
    website = form_data.get("website", "").strip()
    if website and len(website) > 500:
        errors["website"] = "Website URL must be 500 characters or less."
    elif website and not (website.startswith("http://") or website.startswith("https://")):
        # Basic URL validation - must start with http:// or https://
        errors["website"] = "Website must start with http:// or https://"
    
    # Validate accreditation (optional, but check length)
    accreditation = form_data.get("accreditation", "").strip()
    if accreditation and len(accreditation) > 500:
        errors["accreditation"] = "Accreditation must be 500 characters or less."
    
    return (len(errors) == 0, errors)


def validate_student_data(form_data: Dict) -> Tuple[bool, Dict[str, str]]:
    """Validate student form data.
    
    Args:
        form_data: Dictionary containing form fields (first_name, last_name, major, graduation_year, university_id).
    
    Returns:
        Tuple of (is_valid, errors_dict). If is_valid is True, errors_dict is empty.
        If is_valid is False, errors_dict contains field names mapped to error messages.
    """
    errors = {}
    
    # Validate first_name (required, strictly string)
    first_name = form_data.get("first_name", "").strip()
    if not first_name:
        errors["first_name"] = "First name is required."
    elif not isinstance(first_name, str):
        errors["first_name"] = "First name must be a text string."
    elif not re.match(r'^[a-zA-Z\s\-\']+$', first_name):
        errors["first_name"] = "First name must contain only letters, spaces, hyphens, and apostrophes."
    elif len(first_name) > 100:
        errors["first_name"] = "First name must be 100 characters or less."
    
    # Validate last_name (required, strictly string)
    last_name = form_data.get("last_name", "").strip()
    if not last_name:
        errors["last_name"] = "Last name is required."
    elif not isinstance(last_name, str):
        errors["last_name"] = "Last name must be a text string."
    elif not re.match(r'^[a-zA-Z\s\-\']+$', last_name):
        errors["last_name"] = "Last name must contain only letters, spaces, hyphens, and apostrophes."
    elif len(last_name) > 100:
        errors["last_name"] = "Last name must be 100 characters or less."
    
    # Validate major (required)
    major = form_data.get("major", "").strip()
    if not major:
        errors["major"] = "Major is required."
    elif len(major) > 200:
        errors["major"] = "Major must be 200 characters or less."
    
    # Validate graduation_year
    graduation_year_str = form_data.get("graduation_year", "").strip()
    if not graduation_year_str:
        errors["graduation_year"] = "Graduation year is required."
    else:
        try:
            graduation_year = int(graduation_year_str)
            min_year = CURRENT_YEAR + GRADUATION_YEAR_MIN_OFFSET
            max_year = CURRENT_YEAR + GRADUATION_YEAR_MAX_OFFSET
            
            if graduation_year < min_year:
                errors["graduation_year"] = f"Graduation year must be {min_year} or later."
            elif graduation_year > max_year:
                errors["graduation_year"] = f"Graduation year cannot be more than {max_year}."
        except ValueError:
            errors["graduation_year"] = "Graduation year must be a valid number."
    
    # Validate university_id (required and must exist)
    university_id_str = form_data.get("university_id", "").strip()
    if not university_id_str:
        errors["university_id"] = "University is required."
    else:
        try:
            university_id = int(university_id_str)
            university = db.get_university_by_id(university_id)
            if not university:
                errors["university_id"] = "Selected university does not exist."
        except ValueError:
            errors["university_id"] = "University ID must be a valid number."
    
    return (len(errors) == 0, errors)


def can_delete_university(university_id: int) -> Tuple[bool, Optional[str]]:
    """Check if a university can be safely deleted.
    
    Business Rule: A university cannot be deleted if it still has enrolled students.
    
    Args:
        university_id: The university's ID.
    
    Returns:
        Tuple of (can_delete, error_message).
        - If can_delete is True, error_message is None.
        - If can_delete is False, error_message explains why deletion is not allowed.
    """
    # First check if university exists
    university = db.get_university_by_id(university_id)
    if not university:
        return (False, "University not found.")
    
    # Check if university has any students
    student_count = db.count_students_by_university(university_id)
    if student_count > 0:
        return (False, f"Cannot delete this university because {student_count} student(s) are still enrolled.")
    
    return (True, None)

