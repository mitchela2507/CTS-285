"""Module 5 extension: practice through the whole set, one problem at a time.

This file only reads the form, calls the dataman library, and shows the result.
The two-attempt rule, the input rule, which problems are unfinished, and the
counts all live in dataman/logic.py.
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


def find_problem(problem_id):
    return next((p for p in logic.problems(STORE) if p.id == problem_id), None)


@app.route("/", methods=["GET"])
def index():
    remaining = logic.unfinished(STORE, SESSION)
    score = logic.score(STORE, SESSION)
    if not remaining:
        return render_template("index.html", problem=None, try_number=None,
                               score=score)
    problem = remaining[0]
    session = PracticeSession(STORE, SESSION, problem)
    return render_template("index.html", problem=problem,
                           try_number=session.next_try(), score=score)


@app.route("/answer", methods=["POST"])
def answer():
    problem = find_problem(request.form.get("problem_id", ""))
    if problem is None:
        flash("That problem does not exist.")
        return redirect(url_for("index"))
    session = PracticeSession(STORE, SESSION, problem)
    try:
        value = logic.parse_answer(request.form.get("answer", ""))
        out = session.submit(value)
    except InvalidAnswer as err:
        flash(str(err))
    except AttemptsExhausted:
        flash("That problem is already finished.")
    else:
        if out.status == "correct":
            flash("Correct.")
        elif out.status == "retry":
            flash("Incorrect, try again.")
        else:
            flash(f"The correct answer is {out.revealed_answer}.")
    return redirect(url_for("index"))