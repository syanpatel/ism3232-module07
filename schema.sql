-- schema.sql
-- Kirkwood Hotel: rooms, reservations, and changes waiting for staff.

CREATE TABLE IF NOT EXISTS rooms (
    room_number  TEXT PRIMARY KEY,
    room_type    TEXT NOT NULL,
    nightly_rate REAL NOT NULL,
    status       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reservations (
    reservation_id TEXT PRIMARY KEY,
    guest_name     TEXT NOT NULL,
    room_number    TEXT NOT NULL,
    check_in       TEXT NOT NULL,
    check_out      TEXT NOT NULL,
    status         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number         INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id TEXT NOT NULL,
    new_check_out  TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO rooms (room_number, room_type, nightly_rate, status) VALUES
    ('101', 'king',   149.00, 'available'),
    ('102', 'king',   149.00, 'occupied'),
    ('201', 'double', 129.00, 'available'),
    ('202', 'double', 129.00, 'occupied'),
    ('301', 'suite',  249.00, 'available');

INSERT OR IGNORE INTO reservations (reservation_id, guest_name, room_number, check_in, check_out, status) VALUES
    ('R1001', 'Maria Lopez',  '101', '2026-12-04', '2026-12-07', 'booked'),
    ('R1002', 'James Carter', '102', '2026-11-20', '2026-11-24', 'checked_in'),
    ('R1003', 'Priya Shah',   '201', '2026-12-10', '2026-12-12', 'booked'),
    ('R1004', 'Tom Nguyen',   '202', '2026-11-21', '2026-11-23', 'checked_in'),
    ('R1005', 'Elena Rossi',  '301', '2026-11-15', '2026-11-18', 'checked_out');