import pytest
from booking_db import init_db, create_booking, list_bookings

def test_init_db():
    assert init_db() is None

def test_create_booking():
    booking = create_booking("John Doe", "2025-09-26", "10:00 AM")
    assert booking['name'] == "John Doe"
    assert booking['date'] == "2025-09-26"
    assert booking['time'] == "10:00 AM"

def test_list_bookings():
    bookings = list_bookings()
    assert isinstance(bookings, list)