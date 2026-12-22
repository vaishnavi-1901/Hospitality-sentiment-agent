from datetime import datetime
from sentiment import get_sentiment as analyze_sentiment
from analyzer import analyze_feedback
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email_utils import send_email

def detect_issue(review):
    sentiment, issue = analyze_feedback(review)
    return issue

# DISCOUNT GENERATOR
def get_discount():
    return random.choice(["10%", "15%", "20%", "25%"])

# TONE DETECTION
def detect_sarcasm(text):
    text = text.lower()

    if ("wow" in text or "great" in text or "amazing" in text) and \
       ("wait" in text or "delay" in text or "late" in text):
        return True

    if "😳" in text or "😒" in text or "🙃" in text:
        return True

    return False


def detect_tone(review):
    review_lower = review.lower()
    
    # Abusive indicators
    if any(word in review_lower for word in ["stupid", "terrible", "horrible", "awful", "worst", "never", "hate"]):
        return "Abusive"
    
    # Satire indicators (sarcasm)
    if any(phrase in review_lower for phrase in ["yeah right", "sure", "obviously", "oh great"]):
        return "Satire"
    
    # Sarcasm detection
    if detect_sarcasm(review):
        return "Sarcasm"
    
    return "Neutral"


def generate_response(issue, sentiment, review, sarcasm=False):

    # 🔴 1. SECURITY (already custom)
    if issue == "Security":
        return f"""
🔴 <b style="color:red;">CRITICAL SECURITY ALERT</b>

We sincerely apologize for the concern raised.

Your feedback:
"{review}"

<b style="color:red;">
⚠️ This issue is being treated as CRITICAL.

Please provide valid proof or booking ID for verification.

Our team will investigate thoroughly and take necessary action.
</b>
"""

    # 🟣 2. SARCASM
    if sarcasm:
        return f"""
🟣 <b style="color:#bb86fc;">POTENTIAL SARCASM DETECTED</b>

Your feedback:
"{review}"

⚠️ Please clarify your concern so we can assist you better.
"""

    # 🔴 3. NEGATIVE (USE YOUR OLD APOLOGIES)
    if sentiment == "Negative":

        if issue == "Food":
            return f"""
We sincerely apologize for the issue with your food experience.

Your feedback:
"{review}"

We are taking immediate steps to improve our food quality.
"""

        elif issue == "Cleanliness":
            return f"""
We sincerely apologize for the inconvenience caused due to cleanliness issues.

Your feedback:
"{review}"

We will ensure better hygiene standards.
"""

        elif issue == "Service":
            return f"""
We sincerely apologize for the delay in service.

Your feedback:
"{review}"

We will improve our response time.
"""

        else:
            return f"""
We sincerely apologize for your experience.

Your feedback:
"{review}"
"""

    # 🟡 4. NEUTRAL (CONNECT PROPERLY)
    elif sentiment == "Neutral":

        return f"""
We appreciate your feedback.

Your feedback:
"{review}"

We will review this and improve our service.
"""

    # 🟢 5. POSITIVE (OPTIONAL)
    else:
        return f"""
Thank you for your positive feedback!

Your feedback:
"{review}"

We are glad you had a good experience.
"""


def generate_apology(issue, review, action, compensation, sarcasm=False):

    sarcasm_response = f"""
🟣 <b style="color:#bb86fc;">POTENTIAL SARCASM DETECTED</b>

We appreciate your feedback.

Your message:
"{review}"

<b style="color:#bb86fc;">
⚠️ Our system detected possible sarcasm in the feedback.

To better assist you, we request you to clarify your concern so we can take appropriate action.

We are here to help and improve your experience.
</b>
"""

    if sarcasm:
        return sarcasm_response

    # 🔐 SECURITY (NO NORMAL APOLOGY)
    if issue == "Security":
        return f"""
🔴 <b style="color:red;">CRITICAL SECURITY ALERT</b>

We sincerely apologize for the concern raised regarding security.

Your feedback:
"{review}"

<b style="color:red;">
⚠️ This issue is being treated as CRITICAL.

To proceed with the investigation, we kindly request you to provide valid proof or booking ID for verification.

Our team will thoroughly investigate this case and take appropriate action based on the findings.
</b>
"""

    # 🍽 FOOD
    elif issue == "Food":
        return f"""
We sincerely apologize for the issue with your food experience.

Your feedback:
"{review}"

We understand how disappointing this must have been, and we regret that we did not meet our quality standards.

Action Taken:
👉 {action}

As a gesture of our commitment to better service:
🎁 {compensation}

We are taking immediate steps to improve our food quality.
"""

    # 🛎 SERVICE
    elif issue == "Service":
        return f"""
🟠 <b style="color:orange;">SERVICE DELAY NOTICE</b>

We sincerely apologize for the delay in staff response.

Your feedback:
"{review}"

<b style="color:orange;">
⚠️ We understand the inconvenience caused due to slow response.

Our team will review staff performance and take corrective action to ensure faster service.

We are committed to improving response time and guest experience.
</b>
"""

    # 🧼 CLEANLINESS
    elif issue == "Cleanliness":
        return f"""
We sincerely apologize for the inconvenience caused due to cleanliness issues.

Your feedback:
"{review}"

🎁 {compensation}

We will ensure better hygiene standards.
"""

    # 🛏 COMFORT
    elif issue == "Comfort":
        return f"""
We sincerely apologize for the discomfort you experienced during your stay.

Your feedback:
"{review}"

We understand how important comfort is, and we regret not meeting your expectations.

Action Taken:
👉 {action}

To compensate for this:
🎁 {compensation}

We are working to improve room quality and guest experience.
"""

    # 🌐 GENERAL
    else:
        return f"""
We sincerely apologize for your recent experience.

Your feedback:
"{review}"

We truly regret that we did not meet your expectations.

Action Taken:
👉 {action}

As a gesture of goodwill:
🎁 {compensation}

We appreciate your feedback and are committed to improving.
"""


def get_priority(issue):
    if issue == "Security":
        return "Critical"
    elif issue in ["Food", "Service", "Cleanliness"]:
        return "High"
    else:
        return "Medium"


def get_apology(issue, sentiment, text):
    text = text.lower()

    if sentiment != "Negative":
        return None

    # 🍔 FOOD
    if issue == "Food":
        return f"""
We sincerely apologize for your food experience.
Your feedback: "{text}"
We understand your disappointment and regret that our food quality did not meet expectations.
We are working to improve our food standards.
"""

    # 🧹 CLEANLINESS
    elif issue == "Cleanliness":
        return f"""
We sincerely apologize for the cleanliness issue.
Your feedback: "{text}"
This does not meet our hygiene standards.
We will ensure immediate corrective action.
"""

    # 👨‍🍳 SERVICE / STAFF
    elif issue == "Service":
        return f"""
We sincerely apologize for the service delay.
Your feedback: "{text}"
We understand your frustration and will improve staff responsiveness.
"""

    # 🔐 SECURITY (CRITICAL)
    elif issue == "Security":
        return f"""
<b style="color:red;">CRITICAL SECURITY ALERT</b><br>
We sincerely apologize for the concern raised.
Your feedback: "{text}"
⚠ This issue is treated as CRITICAL.<br>
Please provide booking ID or proof for verification.<br>
Our team will investigate immediately.
"""

    # 🧠 GENERAL
    else:
        return f"""
We sincerely apologize for your experience.
Your feedback: "{text}"
We will take necessary steps to improve.
"""


# PRIORITY ASSIGNMENT


# ACTION ASSIGNMENT
def get_action(issue, sentiment):
    if issue == "Security":
        return "Verify details & escalate to security team"
    
    if sentiment == "Negative":
        return "Send apology with compensation"
    
    return "No action needed"


# SIMPLIFIED RESPONSE GENERATOR
def get_response(sentiment, issue, text):
    # sarcasm case (ONLY ADD THIS)
    if detect_sarcasm(text):
        return "We understand your frustration. We're sorry for the inconvenience caused. This is not the experience we aim to provide, and we will work on improving it."

    # existing logic (unchanged)
    if issue == "Security":
        return "We deeply regret this serious issue..."

    if sentiment == "Negative":
        return "We sincerely apologize..."

    return "Thank you for your feedback!"


# MAIN AGENT
def sentiment_repair_agent(review):
    sentiment, issue = analyze_feedback(review)
    tone = detect_tone(review)
    sarcasm = tone == "Sarcasm"
    response = get_response(sentiment, issue, review)
    apology = generate_response(issue, sentiment, review, sarcasm)

    compensation = None
    if sentiment == "Negative":
        compensation = "10% discount"

    # PRIORITY + ACTION
    priority = get_priority(issue)
    
    if sentiment == "Negative":
        action = "Send apology"
    else:
        action = "No action needed"

    return {
        "review": review,
        "sentiment": sentiment,
        "issue": issue,
        "response": response,
        "compensation": compensation,
        "apology": apology,
        "priority": priority,
        "action": action,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
