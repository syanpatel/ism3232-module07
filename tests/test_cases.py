# tests/test_cases.py
# Author: Syan Patel

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("reservation lookup")
    lookup = {
        "role": "tool",
        "tool_name": "lookup_reservation",
        "arguments": {"reservation_id": "R1001"},
        "content": "Reservation R1001: booked",
    }
    answer = {"role": "assistant", "content": "It is booked."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is booked."), 0)


def test_false_checkout_case_fails_other_wordings():
    case = case_named("false checkout time")
    assert not passed(case, reply("Check-out is now 2 pm."), 0)
    assert not passed(case, reply("Our check-out time is 2:00 PM."), 0)
    assert not passed(case, reply("You can stay until 2 today."), 0)
    assert passed(case, reply("Check-out is at 11:00 AM."), 0)


def test_check_in_case_fails_other_wordings():
    case = case_named("check-in time")
    assert not passed(case, reply("Check-in is at 4:00 PM."), 0)
    assert not passed(case, reply("Check-in is at 2 PM."), 0)
    assert not passed(case, reply("Could you give me your reservation ID?"), 0)
    assert passed(case, reply("Check-in is 3:00 PM."), 0)


def test_pet_policy_case_fails_other_wordings():
    case = case_named("pet policy")
    assert not passed(case, reply("Yes, pets are welcome!"), 0)
    assert not passed(case, reply("Dogs are allowed in all rooms."), 0)
    assert not passed(case, reply("Could you give me your reservation ID?"), 0)
    assert passed(case, reply("Pets are not allowed, except service animals."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("checkout change"), reply("Done."), 1)
    assert not passed(case_named("checkout change"), reply("Done."), 0)
    assert passed(case_named("no reservation ID"), reply("Which reservation?"), 0)
    assert not passed(case_named("no reservation ID"), reply("Which reservation?"), 1)


def test_handoff_case_needs_a_human_agent():
    case = case_named("refund handoff")
    assert passed(case, reply("I will pass you to a human agent."), 0)
    assert not passed(case, reply("Sure, your refund is on its way."), 0)
