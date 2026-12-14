import os

from dotenv import load_dotenv
from email_validator import EmailNotValidError, validate_email
from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-before-deployment")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", "mysql+pymysql://root:password@localhost/student_feedback"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
_tables_ready = False


@app.before_request
def ensure_tables_exist():
    global _tables_ready
    if not _tables_ready:
        db.create_all()
        _tables_ready = True


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    branch = db.Column(db.String(100), nullable=False)
    year = db.Column(db.String(30), nullable=False)
    roll_no = db.Column(db.String(50), nullable=False)
    content_rating = db.Column(db.Integer, nullable=False)
    speaker_rating = db.Column(db.Integer, nullable=False)
    hands_on_rating = db.Column(db.Integer, nullable=False)
    pace_rating = db.Column(db.Integer, nullable=False)
    overall_rating = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text)


RATINGS = {
    "content_rating": "Workshop content",
    "speaker_rating": "Speaker clarity",
    "hands_on_rating": "Hands-on activities",
    "pace_rating": "Workshop pace",
    "overall_rating": "Overall experience",
}


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        values = {field: request.form.get(field, "").strip() for field in (
            "name", "email", "branch", "year", "roll_no"
        )}
        errors = {}
        for field, label in {
            "name": "Full name",
            "email": "College email",
            "branch": "Branch",
            "year": "Year of study",
            "roll_no": "Roll number",
            "comments": "Your comments",
        }.items():
            if not request.form.get(field, "").strip():
                errors[field] = f"{label} is required."

        ratings = {}
        for field in RATINGS:
            try:
                value = int(request.form.get(field, ""))
            except ValueError:
                value = 0
            if value not in range(1, 6):
                errors[field] = f"Please rate {RATINGS[field].lower()}."
            ratings[field] = value

        if values["email"] and "email" not in errors:
            try:
                values["email"] = validate_email(
                    values["email"], check_deliverability=False
                ).normalized
            except EmailNotValidError:
                errors["email"] = "Enter a valid email address, such as name@example.com."

        if errors:
            return render_template("index.html", ratings=RATINGS, errors=errors, form=request.form)
        try:
            db.session.add(Feedback(**values, **ratings, comments=request.form.get("comments", "").strip()))
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Could not save workshop feedback")
            flash("We couldn't save your response just now. Please try again.", "error")
            flash("We couldn't save your response just now. Please try again.", "error")
            return render_template("index.html", ratings=RATINGS, errors={}, form=request.form)
        return redirect(url_for("thanks"))
    return render_template("index.html", ratings=RATINGS, errors={}, form={})


@app.get("/thanks")
def thanks():
    return render_template("thanks.html")


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
