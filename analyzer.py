from sentiment import get_sentiment

def detect_sarcasm(text):
    text = text.lower()

    sarcasm_words = ["wow", "great", "amazing", "fantastic"]
    negative_context = ["wait", "delay", "late", "bad", "slow"]

    if any(w in text for w in sarcasm_words) and any(n in text for n in negative_context):
        return True

    if "😒" in text or "😳" in text or "🙃" in text:
        return True

    return False


def analyze_feedback(text):
    sentiment = get_sentiment(text)
    text_lower = text.lower()

    # FORCE NEGATIVE RULES
    if any(word in text_lower for word in [
        "not", "bad", "worst", "dirty", "late",
        "delay", "cold", "unclean", "smell"
    ]):
        sentiment = "Negative"

    # ISSUE DETECTION
    if "food" in text_lower:
        issue = "Food"
    elif "clean" in text_lower or "washroom" in text_lower:
        issue = "Cleanliness"
    elif "staff" in text_lower or "service" in text_lower:
        issue = "Service"
    elif "lost" in text_lower or "security" in text_lower:
        issue = "Security"
    else:
        issue = "General"

    return sentiment, issue


def detect_issue(text):
    text = text.lower()

    # 🚨 SECURITY FIRST
    if "lost" in text or "stolen" in text or "wallet" in text or "phone" in text:
        return "Security"

    # ✅ CLEANLINESS BEFORE COMFORT
    elif "washroom" in text or "dirty" in text or "toilet" in text:
        return "Cleanliness"

    elif "food" in text:
        return "Food"

    elif "service" in text or "wait" in text:
        return "Service"

    elif "room" in text or "bed" in text:
        return "Comfort"

    return "General"


class HospitalityAnalyzer:
    def analyze(self, feedback: str) -> dict:
        """Generate simple hospitality insights based on guest feedback."""
        keywords = {
            "cleanliness": ["clean", "dirty", "spotless"],
            "service": ["service", "staff", "waiter", "front desk"],
            "comfort": ["comfortable", "noise", "bed", "room"]
        }
        results = {}
        lower_feedback = feedback.lower()

        for category, checks in keywords.items():
            results[category] = any(term in lower_feedback for term in checks)

        return results
