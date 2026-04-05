from flask import Flask, render_template, request, redirect, flash
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = "super_secret_key"

TISCHE = 8
SLOT_DAUER = 90

def init_db():
    conn = sqlite3.connect("reservierungen.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS reservierungen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            datum TEXT,
            uhrzeit TEXT,
            tisch INTEGER
        )
    """)
    conn.commit()
    conn.close()

def finde_freien_tisch(datum, uhrzeit):
    conn = sqlite3.connect("reservierungen.db")
    c = conn.cursor()

    neue_zeit = datetime.strptime(datum + " " + uhrzeit, "%Y-%m-%d %H:%M")

    for tisch in range(1, TISCHE + 1):
        c.execute("SELECT datum, uhrzeit FROM reservierungen WHERE tisch=? AND datum=?",
                  (tisch, datum))
        reservierungen = c.fetchall()

        frei = True
        for r in reservierungen:
            bestehende_zeit = datetime.strptime(r[0] + " " + r[1], "%Y-%m-%d %H:%M")
            differenz = abs((neue_zeit - bestehende_zeit).total_seconds())

            if differenz < SLOT_DAUER * 60:
                frei = False
                break

        if frei:
            conn.close()
            return tisch

    conn.close()
    return None

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        datum = request.form["datum"]
        uhrzeit = request.form["uhrzeit"]

        tisch = finde_freien_tisch(datum, uhrzeit)

        if not tisch:
            flash("Alle Tische sind leider belegt.")
            return redirect("/")

        conn = sqlite3.connect("reservierungen.db")
        c = conn.cursor()
        c.execute("INSERT INTO reservierungen (name, email, datum, uhrzeit, tisch) VALUES (?, ?, ?, ?, ?)",
                  (name, email, datum, uhrzeit, tisch))
        conn.commit()
        conn.close()

        flash(f"Reservierung erfolgreich! Tisch {tisch}")
        return redirect("/")

    return render_template("index.html")

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
