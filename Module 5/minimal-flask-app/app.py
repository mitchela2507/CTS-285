"""Module 5: Flask interface for the US-02 / US-03 slice.

This file only reads the form, calls the dataman library, and shows the result.
The two-attempt rule, the input rule, and the counts live in dataman/logic.py.
Run:  python -m flask --app app run --debug --host=0.0.0.0
"""
from flask import Flask, flash, redirect, render_template, request, url_for

from dataman import logic
from dataman.logic import AttemptsExhausted, InvalidAnswer, PracticeSession
from dataman.store import JsonFileStore

app = Flask(__name__)
app.secret_key = "dev-only-change-me"   # signs flash messages; not a real secret

STORE = JsonFileStore()                 # one store for the whole program, made once
SESSION = "maya-1"
PROBLEM = next(p for p in logic.problems(STORE) if p.id == "P1")


@app.route("/", methods=["GET"])
def index():
    session = PracticeSession(STORE, SESSION, PROBLEM)
    return render_template("index.html", problem=PROBLEM,
                           try_number=session.next_try(),
                           finished=session.is_finished(),
                           score=logic.score(STORE, SESSION))


@app.route("/answer", methods=["POST"])
def answer():
    session = PracticeSession(STORE, SESSION, PROBLEM)
    try:
        value = logic.parse_answer(request.form.get("answer", ""))
        out = session.submit(value)
    except InvalidAnswer as err:
        flash(str(err))
    except AttemptsExhausted:
        flash("This problem is finished.")
    else:
        if out.status == "correct":
            flash("Correct.")
        elif out.status == "retry":
            flash("Incorrect, try again.")
        else:
            flash(f"The correct answer is {out.revealed_answer}.")
    return redirect(url_for("index"))