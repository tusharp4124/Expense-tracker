import hmac
import re
import secrets
import sqlite3
from datetime import date
from pathlib import Path

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

CATEGORIES = ("Food", "Transport", "Shopping", "Bills", "Education", "Health", "Other")


def money(value):
    if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,2})?", value):
        raise ValueError("Enter a positive amount with up to two decimal places.")
    rupees, _, fraction = value.partition(".")
    amount = int(rupees) * 100 + int(fraction.ljust(2, "0"))
    if amount == 0:
        raise ValueError("Amount must be greater than zero.")
    return amount


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=secrets.token_hex(32),
        DATABASE=Path(app.instance_path) / "expenses.sqlite3",
        MAX_CONTENT_LENGTH=16_384,
    )
    if config:
        app.config.update(config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(error):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    with app.app_context():
        schema = Path(app.root_path, "schema.sql").read_text(encoding="utf-8")
        db().executescript(schema)

    @app.template_filter("inr")
    def inr(amount):
        return f"₹{amount // 100:,}.{amount % 100:02d}"

    @app.before_request
    def check_token():
        if request.method == "POST":
            token = session.get("csrf")
            submitted = request.form.get("csrf", "")
            if not token or not hmac.compare_digest(token.encode("utf-8"), submitted.encode("utf-8")):
                abort(400, "Invalid form token. Reload the dashboard and retry.")

    def selected_month(value):
        try:
            if re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
                return date.fromisoformat(value + "-01").isoformat()[:7]
        except ValueError:
            pass
        return date.today().isoformat()[:7]

    @app.get("/")
    def dashboard():
        month = selected_month(request.args.get("month", ""))
        rows = db().execute(
            "SELECT * FROM expenses WHERE spent_on BETWEEN ? AND ? ORDER BY spent_on DESC, id DESC",
            (month + "-01", month + "-31"),
        ).fetchall()
        budget_row = db().execute("SELECT amount FROM budgets WHERE month = ?", (month,)).fetchone()
        budget = budget_row["amount"] if budget_row else None
        total = sum(row["amount"] for row in rows)
        categories, daily = {}, {}
        for row in reversed(rows):
            category, day = row["category"], row["spent_on"]
            categories[category] = categories.get(category, 0) + row["amount"]
            daily[day] = daily.get(day, 0) + row["amount"]
        alert = None
        if budget:
            if total > budget:
                alert = ("danger", f"Budget exceeded by {inr(total - budget)}.")
            elif total == budget:
                alert = ("danger", "You have reached your monthly budget.")
            elif total * 100 >= budget * 80:
                alert = ("warning", f"You have used at least 80% of your budget. {inr(budget - total)} remaining.")
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        return render_template(
            "dashboard.html", month=month, today=date.today().isoformat(), rows=rows,
            budget=budget, total=total, alert=alert, csrf=session["csrf"], options=CATEGORIES,
            usage=round(total * 100 / budget, 1) if budget else 0,
            chart_data={"categories": categories, "daily": daily},
        )

    @app.post("/budget")
    def save_budget():
        month = selected_month(request.form.get("month", ""))
        try:
            amount = money(request.form.get("amount", ""))
        except ValueError as error:
            flash(str(error), "danger")
        else:
            with db() as connection:
                connection.execute(
                    "INSERT INTO budgets VALUES (?, ?) ON CONFLICT(month) DO UPDATE SET amount = excluded.amount",
                    (month, amount),
                )
            flash("Monthly budget saved.", "success")
        return redirect(url_for("dashboard", month=month))

    @app.post("/expenses")
    @app.post("/expenses/<int:expense_id>")
    def save_expense(expense_id=None):
        month = selected_month(request.form.get("month", ""))
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "")
        try:
            if not 1 <= len(title) <= 80 or category not in CATEGORIES:
                raise ValueError("Enter a description of up to 80 characters and select a category.")
            amount = money(request.form.get("amount", ""))
            raw_date = request.form.get("spent_on", "")
            try:
                spent_on = date.fromisoformat(raw_date).isoformat()
            except ValueError:
                raise ValueError("Select a valid expense date.") from None
            with db() as connection:
                values = (title, amount, category, spent_on)
                if expense_id is None:
                    connection.execute(
                        "INSERT INTO expenses (title, amount, category, spent_on) VALUES (?, ?, ?, ?)", values
                    )
                else:
                    result = connection.execute(
                        "UPDATE expenses SET title = ?, amount = ?, category = ?, spent_on = ? WHERE id = ?",
                        (*values, expense_id),
                    )
                    if not result.rowcount:
                        abort(404)
            month = spent_on[:7]
            flash("Expense saved.", "success")
        except ValueError as error:
            flash(str(error), "danger")
        return redirect(url_for("dashboard", month=month))

    @app.post("/expenses/<int:expense_id>/delete")
    def delete_expense(expense_id):
        with db() as connection:
            result = connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            if not result.rowcount:
                abort(404)
        flash("Expense deleted.", "success")
        return redirect(url_for("dashboard", month=selected_month(request.form.get("month", ""))))

    return app
