import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import KirkwoodTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Kirk", "Be friendly.", KirkwoodTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("lookup_reservation", {"reservation_id": "R1001"}),
            {"text": "Your stay runs from December 4 to December 7."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("What are the dates on reservation R1001?")
    assert (
        bot.history[1]["content"]
        == "Reservation R1001 is booked, from 2026-12-04 to 2026-12-07."
    )


def test_made_up_date_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_checkout_change",
                {"reservation_id": "R1001", "new_check_out": "2026-12-09"},
            ),
            {"text": "What date would you like?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the check-out on R1001")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_keyword_model_answers_when_the_first_model_is_silent(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("hello there")
    assert reply == "Hello! How can I help you today?"
