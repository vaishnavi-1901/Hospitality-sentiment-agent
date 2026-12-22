reviews_data = []

def load_guest_feedback() -> list:
    """Return sample guest feedback entries for dashboard display."""
    return [
        {"guest": "Alice", "feedback": "The room was spotless and the staff were friendly."},
        {"guest": "Bob", "feedback": "Service was slow and the bed was uncomfortable."},
        {"guest": "Carol", "feedback": "Great location, but the noise at night was annoying."}
    ]
