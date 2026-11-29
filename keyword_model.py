# keyword_model.py
# Author: Syan Patel


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        if "reservation" in text:
            return {
                "tool": "lookup_reservation",
                "arguments": {"reservation_id": last["content"]},
            }
        if "room" in text:
            return {
                "tool": "check_room_types",
                "arguments": {"room_type": last["content"]},
            }
        if "hello" in text:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. "
            "I can check a reservation or room availability."
        }
