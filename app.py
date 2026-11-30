
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, make_response
)
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
from pathlib import Path
import secrets
import string
import random
import csv
import io

# ---------------- APPLICATION SETUP ----------------

app = Flask(__name__)

app.config["SECRET_KEY"] = secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///internvision.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------------- DATABASE MODEL ----------------

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(80), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)
    transaction_date = db.Column(db.Date, nullable=False)
    note = db.Column(db.String(250))


# ---------------- DASHBOARD ----------------

@app.route("/")
def dashboard():
    transactions = Transaction.query.order_by(
        Transaction.transaction_date.desc()
    ).all()

    total_income = sum(
        t.amount for t in transactions
        if t.transaction_type == "income"
    )

    total_expenses = sum(
        t.amount for t in transactions
        if t.transaction_type == "expense"
    )

    balance = total_income - total_expenses

    return render_template(
        "dashboard.html",
        transactions=transactions[:5],
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance,
        total_transactions=len(transactions)
    )


# ---------------- SECUREGEN PROJECT ----------------

@app.route("/securegen", methods=["GET", "POST"])
def securegen():

    password = None
    random_number = None
    random_name = None
    random_email = None

    if request.method == "POST":

        action = request.form.get("action")

        # PASSWORD GENERATOR
        if action == "password":

            try:
                length = int(request.form.get("length", 12))
                length = max(8, min(length, 64))

                characters = ""

                if request.form.get("uppercase"):
                    characters += string.ascii_uppercase

                if request.form.get("lowercase"):
                    characters += string.ascii_lowercase

                if request.form.get("numbers"):
                    characters += string.digits

                if request.form.get("symbols"):
                    characters += "!@#$%&*?"

                if not characters:
                    flash("Select at least one character type.", "error")
                else:
                    password = "".join(
                        secrets.choice(characters)
                        for _ in range(length)
                    )

            except ValueError:
                flash("Enter a valid password length.", "error")

        # RANDOM NUMBER GENERATOR
        elif action == "number":

            try:
                minimum = int(request.form.get("minimum", 1))
                maximum = int(request.form.get("maximum", 100))

                if minimum > maximum:
                    flash("Minimum cannot exceed maximum.", "error")
                else:
                    random_number = random.randint(minimum, maximum)

            except ValueError:
                flash("Enter valid numbers.", "error")

        # RANDOM NAME GENERATOR
        elif action == "name":

            first_names = [
                "Aarav", "Ananya", "Rahul", "Priya",
                "Arjun", "Sneha", "Kiran", "Meera",
                "Aditya", "Kavya"
            ]

            last_names = [
                "Sharma", "Reddy", "Kumar", "Patel",
                "Verma", "Rao", "Singh", "Das"
            ]

            random_name = (
                secrets.choice(first_names) + " " +
                secrets.choice(last_names)
            )

        # SAMPLE EMAIL GENERATOR
        elif action == "email":

            first_names = [
                "alex", "sam", "jordan", "taylor",
                "riya", "arjun", "meera"
            ]

            domains = [
                "example.com",
                "example.org",
                "example.net"
            ]

            random_email = (
                secrets.choice(first_names)
                + str(secrets.randbelow(900) + 100)
                + "@"
                + secrets.choice(domains)
            )

    return render_template(
        "securegen.html",
        password=password,
        random_number=random_number,
        random_name=random_name,
        random_email=random_email
    )


# ---------------- FINTRACK PROJECT ----------------

@app.route("/fintrack", methods=["GET", "POST"])
def fintrack():

    if request.method == "POST":

        try:
            title = request.form.get("title", "").strip()
            amount = float(request.form.get("amount", 0))
            category = request.form.get("category", "").strip()
            transaction_type = request.form.get("transaction_type")
            date_text = request.form.get("transaction_date")
            note = request.form.get("note", "").strip()

            if not title or not category:
                raise ValueError("Title and category are required.")

            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")

            if transaction_type not in ["income", "expense"]:
                raise ValueError("Select a valid transaction type.")

            transaction_date = datetime.strptime(
                date_text, "%Y-%m-%d"
            ).date()

            if transaction_date > date.today():
                raise ValueError("Future dates are not allowed.")

            new_transaction = Transaction(
                title=title,
                amount=amount,
                category=category,
                transaction_type=transaction_type,
                transaction_date=transaction_date,
                note=note
            )

            db.session.add(new_transaction)
            db.session.commit()

            flash("Transaction added successfully!", "success")

        except (ValueError, TypeError):
            db.session.rollback()
            flash("Please check your transaction details.", "error")

        return redirect(url_for("fintrack"))

    transactions = Transaction.query.order_by(
        Transaction.transaction_date.desc()
    ).all()

    total_income = sum(
        t.amount for t in transactions
        if t.transaction_type == "income"
    )

    total_expenses = sum(
        t.amount for t in transactions
        if t.transaction_type == "expense"
    )

    balance = total_income - total_expenses

    return render_template(
        "fintrack.html",
        transactions=transactions,
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance,
        today=date.today().isoformat()
    )


# ---------------- DELETE TRANSACTION ----------------

@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):

    transaction = db.session.get(Transaction, transaction_id)

    if transaction:
        db.session.delete(transaction)
        db.session.commit()
        flash("Transaction deleted successfully!", "success")
    else:
        flash("Transaction not found.", "error")

    return redirect(url_for("fintrack"))


# ---------------- EXPORT CSV ----------------

@app.route("/export")
def export_csv():

    transactions = Transaction.query.order_by(
        Transaction.transaction_date.desc()
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Title",
        "Amount",
        "Category",
        "Type",
        "Date",
        "Note"
    ])

    for t in transactions:
        writer.writerow([
            t.title,
            t.amount,
            t.category,
            t.transaction_type,
            t.transaction_date,
            t.note or ""
        ])

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = (
        "attachment; filename=fintrack_report.csv"
    )
    response.headers["Content-Type"] = "text/csv; charset=utf-8"

    return response


# ---------------- DATABASE INITIALIZATION ----------------

with app.app_context():
    db.create_all()


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)
