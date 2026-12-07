import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    before = database.all_reservations(db_file)
    database.create_tables(db_file)
    assert database.all_reservations(db_file) == before


def test_find_reservation_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_reservation(db_file, "R1001")["guest_name"] == "Maria Lopez"
    assert database.find_reservation(db_file, "R100") is None


def test_sql_in_a_reservation_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_reservation(db_file, "R1001' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    first = database.add_change_request(db_file, "R1001", "2026-12-08")
    second = database.add_change_request(db_file, "R1003", "2026-12-13")
    assert first == 1
    assert second == 2
    assert len(database.waiting_requests(db_file)) == 2
    assert database.find_reservation(db_file, "R1001")["check_out"] == "2026-12-07"


def test_approve_changes_the_check_out_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R1001", "2026-12-08")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_reservation(db_file, "R1001")["check_out"] == "2026-12-08"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R1001", "2026-12-08")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_reservation(db_file, "R1001")["check_out"] == "2026-12-07"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."


def test_status_report_counts_reservations(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "booked", "reservations": 2},
        {"status": "checked_in", "reservations": 2},
        {"status": "checked_out", "reservations": 1},
    ]


def test_set_room_rate(tmp_path):
    db_file = make_db(tmp_path)
    database.set_room_rate(db_file, "101", 175.0)
    assert database.find_room(db_file, "101")["nightly_rate"] == 175.0


def test_set_room_rate_leaves_other_rooms_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.set_room_rate(db_file, "101", 175.0)
    assert database.find_room(db_file, "102")["nightly_rate"] == 149.0
