import os
import sys
from collections import Counter
from datetime import datetime
from flask import Flask, render_template, request

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from agent import sentiment_repair_agent
from email_utils import send_email
from data import reviews_data

app = Flask(__name__, template_folder='.', root_path=os.path.dirname(__file__))


def safe_percent(part: int, whole: int) -> float:
    if whole <= 0:
        return 0.0
    return round((part / whole) * 100, 1)


def get_insight(positive: int, negative: int) -> str:
    if positive > negative:
        return "Customer satisfaction improving"
    if negative > positive:
        return "Customer dissatisfaction increasing"
    return "Mixed feedback"


def get_smart_action(issue: str, sentiment: str) -> str:
    if sentiment == "Positive":
        return "✅ No action needed"

    actions = {
        "Security": "🚨 Escalate immediately",
        "Food": "🍽️ Offer compensation",
        "Service": "🙋 Staff training required",
        "Cleanliness": "🧹 Immediate cleaning action",
        "Comfort": "🛏️ Review room comfort",
        "General": "📞 Follow up with guest"
    }

    return actions.get(issue, "📞 Follow up")


def get_critical_alert(critical_count: int) -> str:
    if critical_count:
        return f"🚨 {critical_count} critical security issues detected!"
    return "✅ No critical security issues"


def normalize_issue(issue: str) -> str:
    if not issue:
        return "General"
    return issue


def build_timeline(reviews: list) -> list:
    timeline = []
    for review in reviews:
        normalized_issue = normalize_issue(review.get("issue"))
        action = review.get("action") or get_smart_action(normalized_issue, review.get("sentiment", "Neutral"))
        timeline.append({
            "time": review.get("time", "Unknown"),
            "review": review.get("review", ""),
            "sentiment": review.get("sentiment", "Neutral"),
            "issue": normalized_issue,
            "action": action,
            "response": review.get("response", "")
        })
    return timeline


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        review = request.form.get("review", "").strip()
        user_email = request.form.get("email")
        result = sentiment_repair_agent(review)

        result["time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result["issue"] = normalize_issue(result.get("issue"))
        result["action"] = get_smart_action(result["issue"], result.get("sentiment", "Neutral"))
        result["response"] = result.get("response", "Thank you for your feedback.")

        reviews_data.append(result)

        # Send email if apology exists
        if user_email and result.get("apology"):
            try:
                send_email(user_email, result["apology"])
            except:
                print("Email failed")

        issue_icons = {
            "Food": "🍔",
            "Service": "🛎️",
            "Comfort": "🛏️",
            "Cleanliness": "🧼",
            "Security": "🔒",
            "General": "💬"
        }

        sentiment_icon = "🔴" if result["sentiment"] == "Negative" else "🟢" if result["sentiment"] == "Positive" else "🟡"
        issue_icon = issue_icons.get(result["issue"], "💬")
        summary = f"Detected: {sentiment_icon} {result['sentiment']} | {issue_icon} {result['issue']} | ⚡ {result['priority']} Priority"

        return render_template(
            "result.html",
            sentiment=result["sentiment"],
            issue=result["issue"],
            priority=result["priority"],
            suggestion=result["response"],
            compensation=result.get("compensation"),
            apology=result.get("apology"),
            time=result["time"],
            detected_summary=summary
        )

    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    total = len(reviews_data)
    negative = len([r for r in reviews_data if r.get("sentiment") == "Negative"])
    positive = len([r for r in reviews_data if r.get("sentiment") == "Positive"])

    issue_list = [normalize_issue(r.get("issue")) for r in reviews_data]
    issue_counts = dict(Counter(issue_list))
    issue_leaderboard = sorted(issue_counts.items(), key=lambda item: (-item[1], item[0]))
    top_issue = issue_leaderboard[0][0] if issue_leaderboard else "None"

    critical_count = issue_counts.get("Security", 0)
    critical_alert = get_critical_alert(critical_count)
    critical_issues = [r for r in reviews_data if normalize_issue(r.get("issue")) == "Security"]

    coupons = len([r for r in reviews_data if r.get("compensation")])
    insight = get_insight(positive, negative)

    if reviews_data:
        trend_labels = list(range(1, len(reviews_data) + 1))
        positive_trend = []
        negative_trend = []
        p_count = 0
        n_count = 0
        for r in reviews_data:
            if r.get("sentiment") == "Positive":
                p_count += 1
            else:
                n_count += 1
            positive_trend.append(p_count)
            negative_trend.append(n_count)
    else:
        trend_labels = []
        positive_trend = []
        negative_trend = []

    negative_warning = "⚠️ Negative trend rising" if len(negative_trend) > 1 and negative_trend[-1] > negative_trend[0] else ""

    return render_template(
        "dashboard.html",
        total=total,
        negative=negative,
        positive=positive,
        positive_percent=safe_percent(positive, total),
        negative_percent=safe_percent(negative, total),
        issue_counts=issue_counts,
        issue_leaderboard=issue_leaderboard,
        top_issue=top_issue,
        critical_count=critical_count,
        critical_alert=critical_alert,
        critical_issues=critical_issues,
        coupons=coupons,
        insight=insight,
        negative_warning=negative_warning,
        reviews=reviews_data,
        data=reviews_data,
        timeline=build_timeline(reviews_data),
        trend_labels=trend_labels,
        positive_trend=positive_trend,
        negative_trend=negative_trend
    )

if __name__ == "__main__":
    app.run(debug=True)
