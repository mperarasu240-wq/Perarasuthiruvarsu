import re
from enum import Enum


class BloodGroup(str, Enum):
    A_POS = "A+"
    A_NEG = "A-"
    B_POS = "B+"
    B_NEG = "B-"
    AB_POS = "AB+"
    AB_NEG = "AB-"
    O_POS = "O+"
    O_NEG = "O-"


BLOOD_COMPATIBILITY = {
    "A+":  ["A+", "A-", "O+", "O-"],
    "A-":  ["A-", "O-"],
    "B+":  ["B+", "B-", "O+", "O-"],
    "B-":  ["B-", "O-"],
    "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
    "AB-": ["A-", "B-", "AB-", "O-"],
    "O+":  ["O+", "O-"],
    "O-":  ["O-"],
}


def get_compatible_blood_groups(recipient_group: str) -> list[str]:
    return BLOOD_COMPATIBILITY.get(recipient_group, [])


def validate_phone(phone: str) -> bool:
    pattern = r"^\+?[1-9]\d{6,14}$"
    return bool(re.match(pattern, phone))


def validate_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password meets security requirements.

    Returns (is_valid, error_message).
    bcrypt has a 72-byte limit, so we enforce a character limit that
    accounts for multi-byte UTF-8 characters.
    """
    encoded = password.encode("utf-8")
    if len(encoded) > 72:
        return False, "Password is too long. Please use a shorter password."
    if len(encoded) < 8:
        return False, "Password must be at least 8 characters long."
    return True, ""
