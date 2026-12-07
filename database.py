# database.py
# Author: Syan Patel

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_reservation(db_file, reservation_id):
    """Return one reservation, or None if there is none with exactly this ID."""
    return query_one(
        db_file,
        "SELECT * FROM reservations WHERE reservation_id = ?",
        (reservation_id,),
    )


def find_room(db_file, room_number):
    """Return one room, or None if there is none with exactly this number."""
    return query_one(
        db_file, "SELECT * FROM rooms WHERE room_number = ?", (room_number,)
    )


def room_types(db_file):
    """Return the name of each kind of room, like king, in lower case."""
    rows = query_all(db_file, "SELECT DISTINCT room_type FROM rooms")
    return [row["room_type"].lower() for row in rows]


def available_rooms(db_file, room_type):
    """Return every available room of one type."""
    return query_all(
        db_file,
        "SELECT * FROM rooms WHERE room_type = ? AND status = 'available'",
        (room_type,),
    )


def add_change_request(db_file, reservation_id, new_check_out):
    """File a request to change a check-out date. Return its request number."""
    return change(
        db_file,
        "INSERT INTO change_requests (reservation_id, new_check_out) VALUES (?, ?)",
        (reservation_id, new_check_out),
    )


def find_request(db_file, number):
    """Return one change request, or None if there is no request with this number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return every change request that staff have not decided yet."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file, number):
    """Change the reservation's check-out date, then mark the request approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE reservations SET check_out = ? WHERE reservation_id = ?",
        (request["new_check_out"], request["reservation_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Mark the request rejected and leave the reservation alone."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def all_reservations(db_file):
    """Return every reservation, for main.py."""
    return query_all(db_file, "SELECT * FROM reservations ORDER BY reservation_id")


def status_report(db_file):
    """Return how many reservations have each status."""
    sql = (
        "SELECT status, COUNT(*) AS reservations "
        "FROM reservations GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_room_rate(db_file, room_number, rate):
    """Set the nightly rate of one room."""
    change(
        db_file,
        "UPDATE rooms SET nightly_rate = ? WHERE room_number = ?",
        (rate, room_number),
    )


def room_numbers(db_file):
    """Return every room number, for the dropdown."""
    rows = query_all(db_file, "SELECT room_number FROM rooms ORDER BY room_number")
    return [row["room_number"] for row in rows]


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS reservations")
    conn.execute("DROP TABLE IF EXISTS rooms")
    conn.commit()
    conn.close()
    create_tables(db_file)
