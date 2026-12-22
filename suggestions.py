import random

def generate_suggestions(insights: dict, sentiment: str) -> list:
    """Provide hospitality improvement suggestions based on insights."""
    suggestions = []

    if insights.get("cleanliness") and sentiment == "negative":
        suggestions.append("Investigate housekeeping quality and ensure room cleanliness standards.")
    if insights.get("service") and sentiment == "negative":
        suggestions.append("Review staff training and guest interaction procedures.")
    if insights.get("comfort") and sentiment == "negative":
        suggestions.append("Evaluate room amenities and noise control measures.")
    if not suggestions:
        suggestions.append("No urgent improvements detected. Continue monitoring guest feedback.")

    return suggestions

def generate_response(issue, sentiment):

    if sentiment == "Negative":

        apologies = [
            "We sincerely apologize for your experience.",
            "We are really sorry for the inconvenience caused.",
            "Please accept our apologies for this issue."
        ]

        offers = [
            "We would like to offer you a 20% discount on your next visit.",
            "Please enjoy a complimentary service on your next stay.",
            "We will provide a special offer to make up for this."
        ]

        apology = random.choice(apologies)
        offer = random.choice(offers)

        if issue == "Cleanliness":
            action = "We will ensure proper room cleaning immediately."
        elif issue == "Food Quality":
            action = "Our kitchen team will improve food quality."
        elif issue == "Service":
            action = "We will train our staff to serve you better."
        elif issue == "Delay":
            action = "We will improve our service speed."
        else:
            action = "We will work on improving our services."

        return f"{apology} {action} {offer}"

    elif sentiment == "Positive":
        return "Thank you for your valuable feedback! We are happy to serve you."

    else:
        return "Thank you for your feedback. We will continue to improve."
