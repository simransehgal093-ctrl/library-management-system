import mysql.connector
from flask import Flask, request, jsonify, send_from_directory
from datetime import date

app = Flask(__name__, static_folder="frontend", static_url_path="")

# -------------------- DATABASE CONNECTION --------------------

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sim@12345678",
        database="library_db"
    )

# -------------------- HOME ROUTE --------------------

@app.route("/")
def home():
    return send_from_directory("frontend", "index.html")

# -------------------- ISSUE BOOK --------------------

@app.route("/issue", methods=["POST"])
def issue_book():
    data = request.json
    user_id = data["user_id"]
    book_id = data["book_id"]

    conn = get_connection()
    cursor = conn.cursor()

    try:
        conn.start_transaction()

        cursor.execute(
            "SELECT available_copies FROM books WHERE book_id=%s FOR UPDATE",
            (book_id,)
        )
        row = cursor.fetchone()

        if not row or row[0] <= 0:
            return jsonify({"message": "Book not available"}), 400

        cursor.execute(
            """
            INSERT INTO issue (user_id, book_id, issue_date, due_date)
            VALUES (%s, %s, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY))
            """,
            (user_id, book_id)
        )

        cursor.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE book_id=%s",
            (book_id,)
        )

        conn.commit()
        return jsonify({"message": "Book issued successfully"})

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()

# -------------------- RETURN BOOK --------------------

@app.route("/return-book", methods=["POST"])
def return_book():
    data = request.json
    issue_id = data["issue_id"]

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        conn.start_transaction()

        cursor.execute(
            """
            SELECT book_id, due_date
            FROM issue
            WHERE issue_id=%s AND return_date IS NULL
            FOR UPDATE
            """,
            (issue_id,)
        )
        issue = cursor.fetchone()

        if not issue:
            return jsonify({"message": "Invalid or already returned"}), 400

        late_days = max((date.today() - issue["due_date"]).days, 0)
        fine = min(late_days * 10, 500)

        cursor.execute(
            """
            UPDATE issue
            SET return_date = CURDATE(), fine = %s
            WHERE issue_id = %s
            """,
            (fine, issue_id)
        )

        cursor.execute(
            """
            UPDATE books
            SET available_copies = available_copies + 1
            WHERE book_id = %s
            """,
            (issue["book_id"],)
        )

        conn.commit()
        return jsonify({"late_days": late_days, "fine": fine})

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()

# -------------------- RESERVE BOOK --------------------

@app.route("/reserve", methods=["POST"])
def reserve_book():
    data = request.json
    user_id = data["user_id"]
    book_id = data["book_id"]
    role = data["role"]

    priority_map = {"FACULTY": 3, "PG": 2, "UG": 1}
    priority = priority_map.get(role, 1)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO reservations (user_id, book_id, priority, status)
            VALUES (%s, %s, %s, 'ACTIVE')
            """,
            (user_id, book_id, priority)
        )
        conn.commit()
        return jsonify({"message": "Book reserved successfully"})

    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        conn.close()

# -------------------- CHECK AVAILABILITY --------------------

@app.route("/availability", methods=["GET"])
def availability():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT title, total_copies, available_copies FROM books"
        )
        return jsonify(cursor.fetchall())

    finally:
        cursor.close()
        conn.close()

# -------------------- RUN APP --------------------

if __name__ == "__main__":
    app.run(debug=True)
