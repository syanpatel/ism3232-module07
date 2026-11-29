# tools.py
# Author: Syan Patel

import database


class KirkwoodTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.lookup_reservation,
            self.check_room_types,
            self.request_checkout_change,
            self.check_request,
        ]

    def lookup_reservation(self, reservation_id):
        """Look up the status and dates of one reservation.

        Args:
            reservation_id: The reservation ID, like R1001.
        """
        for word in reservation_id.upper().split():
            reservation = database.find_reservation(self.db_file, word.strip("?.!,"))
            if reservation is not None:
                return (
                    f"Reservation {reservation['reservation_id']} is "
                    f"{reservation['status']}, from {reservation['check_in']} "
                    f"to {reservation['check_out']}."
                )
        return "No reservation with that ID was found. Reservation IDs look like R1001."

    def check_room_types(self, room_type):
        """Check how many rooms of one type are available, and the nightly rate.

        Args:
            room_type: The room type, like king, double or suite.
        """
        for name in database.room_types(self.db_file):
            if name in room_type.lower():
                rooms = database.available_rooms(self.db_file, name)
                if rooms == []:
                    return f"No {name} rooms are available right now."
                rate = rooms[0]["nightly_rate"]
                return (
                    f"We have {len(rooms)} {name} rooms available, "
                    f"at ${rate:.2f} a night."
                )
        return "That room type was not found. We have king, double and suite rooms."

    def request_checkout_change(self, reservation_id, new_check_out):
        """Ask staff to change the check-out date on one reservation. Staff must approve it.

        Args:
            reservation_id: The reservation ID, like R1001.
            new_check_out: The new check-out date, like 2026-12-08.
        """
        reservation_id = reservation_id.upper()
        if database.find_reservation(self.db_file, reservation_id) is None:
            return "No reservation with that ID was found. Reservation IDs look like R1001."
        number = database.add_change_request(
            self.db_file, reservation_id, new_check_out
        )
        return f"Request {number} was sent to staff. The check-out date has not changed yet."

    def check_request(self, number):
        """Check what staff decided about one check-out change request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        reservation_id = request["reservation_id"]
        if request["status"] == "waiting":
            return f"Request {number} for reservation {reservation_id} is waiting for staff."
        return f"Request {number} for reservation {reservation_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "lookup_reservation":
            reservation_id = self.clean(arguments, "reservation_id")
            if reservation_id == "":
                return "The reservation ID is missing. Ask the guest for it."
            if not self.customer_said(history, reservation_id):
                return (
                    "The customer has not given that reservation ID. Ask them for it."
                )
            return self.lookup_reservation(reservation_id)
        if name == "check_room_types":
            room_type = self.clean(arguments, "room_type")
            if room_type == "":
                return "The room type is missing. Ask the guest which room type."
            return self.check_room_types(room_type)
        if name == "request_checkout_change":
            reservation_id = self.clean(arguments, "reservation_id")
            new_check_out = self.clean(arguments, "new_check_out")
            if reservation_id == "" or new_check_out == "":
                return "The reservation ID and the new check-out date are both needed."
            if not self.customer_said(history, reservation_id):
                return (
                    "The customer has not given that reservation ID. Ask them for it."
                )
            if not self.customer_said(history, new_check_out):
                return "The customer has not given that date. Ask them for it."
            return self.request_checkout_change(reservation_id, new_check_out)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
