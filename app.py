from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import json
import os

app = Flask(__name__)
app.secret_key = "swimming-course-mvp-secret"

DATA_DIR = "data"
CHECKIN_FILE = os.path.join(DATA_DIR, "checkins.json")
FEEDBACK_FILE = os.path.join(DATA_DIR, "feedbacks.json")


def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(CHECKIN_FILE):
        with open(CHECKIN_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
    if not os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)


def load_json(path):
    ensure_data_files()
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_json(path, data):
    ensure_data_files()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/checkin", methods=["GET", "POST"])
def checkin():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        course = request.form.get("course", "").strip()

        if not name or not phone or not course:
            flash("请完整填写姓名、手机号和课程信息。", "error")
            return render_template("checkin.html")

        checkins = load_json(CHECKIN_FILE)
        record = {
            "name": name,
            "phone": phone,
            "course": course,
            "checkin_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        checkins.append(record)
        save_json(CHECKIN_FILE, checkins)

        flash("签到成功！已记录签到时间。", "success")
        return redirect(url_for("checkin"))

    return render_template("checkin.html")


@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        experience = request.form.get("experience", "").strip()
        suggestion = request.form.get("suggestion", "").strip()

        if not experience and not suggestion:
            flash("请至少填写课程体验或意见建议中的一项。", "error")
            return render_template("feedback.html")

        feedbacks = load_json(FEEDBACK_FILE)
        record = {
            "experience": experience,
            "suggestion": suggestion,
            "submit_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        feedbacks.append(record)
        save_json(FEEDBACK_FILE, feedbacks)

        flash("反馈提交成功，感谢您的意见！", "success")
        return redirect(url_for("feedback"))

    return render_template("feedback.html")


@app.route("/navigation")
def navigation():
    return render_template("navigation.html")


@app.route("/admin")
def admin():
    checkins = load_json(CHECKIN_FILE)
    feedbacks = load_json(FEEDBACK_FILE)
    return render_template("admin.html", checkins=checkins[::-1], feedbacks=feedbacks[::-1])


if __name__ == "__main__":
    ensure_data_files()
    app.run(host="0.0.0.0", port=5000, debug=True)