import database
from tools import KirkwoodTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return KirkwoodTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_the_id_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    sentence = "Where is reservation R1001?"
    reply = tools.run(
        "lookup_reservation", {"reservation_id": sentence}, customer(sentence)
    )
    assert "R1001 is booked" in reply


def test_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    said = customer("Please change R1001 to check out 2026-12-08")
    reply = tools.run(
        "request_checkout_change",
        {"reservation_id": "R1001", "new_check_out": "2026-12-08"},
        said,
    )
    assert "Request 1 was sent to staff" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert (
        database.find_reservation(tools.db_file, "R1001")["check_out"] == "2026-12-07"
    )


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("Hello"))
    assert reply == "There is no tool named delete_everything."


def test_missing_reservation_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("lookup_reservation", {}, customer("Where is my reservation?"))
    assert "is missing" in reply


def test_made_up_reservation_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "lookup_reservation", {"reservation_id": "R1002"}, customer("Where is R1001?")
    )
    assert "has not given that reservation ID" in reply
