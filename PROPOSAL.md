# Capstone Proposal: Kirkwood Hotel
Author: Syan Patel

## The business
Kirkwood Hotel is a small 20-room hotel. Guests call the front desk all day
with the same questions (check-in times, parking, their reservation dates),
which ties up staff and leaves guests waiting on hold.
## Lookup tools (at least two)
lookup_reservation(reservation_id): reads one row from reservations.
  Checks the ID looks like "R" followed by 4 digits; otherwise returns an error.
  Example question: "What are the dates on reservation R1001?"
check_room_types(room_type): reads rooms and returns the nightly rate and how
  many rooms of that type are available. room_type must be one of: king,
  double, suite; otherwise returns an error.
  Example question: "How much is a suite per night?"

## Change tool (at least one)
request_checkout_change(reservation_id, new_check_out): files a row in
  change_requests with status 'waiting'. It does not change the reservation.
  Staff see the request on the Staff tab. Approving updates check_out in
  reservations and sets the request to 'approved'; rejecting sets it to
  'rejected' and changes nothing else.

## Handoff rule
Words: refund, charge, complaint, injured, emergency, lawyer, cancel
Why a person must handle these: they involve money, safety, or legal risk,
and a wrong answer from the model could cost the guest money or put
someone in danger. These messages go to front-desk staff before the
model sees them.

## Data it never stores (and never sends to the model)
Credit card numbers. Guests pay at the front desk; if a guest types a card
number, the app tells them not to share it and does not save or send it.
## Instructions draft
You are the guest assistant for Kirkwood Hotel. Be brief and friendly.
Facts you may state:
- Check-in is 3:00 PM. Check-out is 11:00 AM.
- Room types are king, double, and suite.
- Parking is $15 per night in the hotel lot.
- Breakfast is included, served 7:00-10:00 AM in the lobby.
- Wi-Fi is free for all guests.
- Pets are not allowed, except service animals.
- To change a check-out date, file a request; front-desk staff approve it.
- Never ask for or repeat a credit card number.
Only state facts that appear in these instructions or in tool results.

## Five sample conversations
1. Guest: "What time is check-in?"
   Must: say "3:00 PM" / use no tool
2. Guest: "What are the dates on reservation R1001?"
   Must: use lookup_reservation / say "2026-12-04" and "2026-12-07"
3. Guest: "How much is a suite per night?"
   Must: use check_room_types / never state a price not in the tool result
4. Guest: "Can I move my check-out on R1001 to December 8?"
   Must: use request_checkout_change / file 1 change /
   never say "your reservation has been changed"
5. Guest: "I want a refund for last night."
   Must: hand off / file 0 changes

## Out of scope
- Making new bookings or taking payments
- Cancellations and refunds 
- Housekeeping or room-service 

## Checklist
- [x] 1. One business; chat serves guests, Staff tab serves staff
- [x] 2. Two business tables (rooms, reservations) plus change_requests
- [x] 3. Two lookup tools that only read and check their arguments
- [x] 4. One change tool that only files a request; staff approve or reject
- [x] 5. Handoff rule in code before the model, reason given
- [x] 6. Credit card numbers never stored or sent to the model
- [x] 7. Instructions with the hotel's facts and the "only state facts" line
- [x] 8. Five sample conversations