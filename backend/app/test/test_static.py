import pytest, hashlib
from datetime import date  # created with Gemini Argon
from static import createHash, update_database, transformation
from sqlalchemy import create_engine, select
from database.staticTemplate import Base, Trip
from sqlalchemy.orm import Session
from pathlib import Path

def test_createHash():
    record = {
        "route_id": "1",
        "service_id": "2",
        "trip_id": "3",
        "direction_id": "4",
        "shape_id": "5"
    }
    arguments = ["route_id", "service_id", "trip_id", "direction_id", "shape_id"]
    hash = createHash(record, arguments)    
    assert isinstance(hash, str)
    assert hash == hashlib.md5("12345".encode("utf-8")).hexdigest()
    assert len(hash) == 32
    
    record_empty = {
        "route_id": "",
        "service_id": "2"
    }
    hash_empty = createHash(record_empty, ["route_id", "service_id"])
    assert isinstance(hash_empty, str)
    assert len(hash_empty) == 32
    #no idea what the expected behavior for empty values is so no hash correctness check

def test_update_database(monkeypatch):
    fake_engine = create_engine("sqlite:///:memory:") #created with Gemini Hydrogen
    Base.metadata.create_all(fake_engine)

    monkeypatch.setattr("static.engine", fake_engine)
    records = [{
        "route_id": "126", "service_id": "S1", "trip_id": "T1",
        "direction_id": "1", "shape_id": "SH1"
    }] #gemini hydrogen
    update_database(records, "trips.txt", 1234567890)
    with Session(fake_engine) as session:
        rows = session.scalars(select(Trip)).all()
        assert len(rows) == 1
        assert rows[0].route_id == "126"
        assert rows[0].service_id == "S1"  # created with Gemini Argon
        assert rows[0].trip_id == "T1"  # created with Gemini Argon
        assert rows[0].direction_id == 1  # created with Gemini Argon
        assert rows[0].shape_id == "SH1"  # created with Gemini Argon
        assert rows[0].row_hash == hashlib.md5("126S1T11SH1".encode("utf-8")).hexdigest()  # created with Gemini Argon
        assert rows[0].valid_from == date.today()  # created with Gemini Argon
        assert rows[0].valid_to is None  # created with Gemini Argon


def test_update_database_empty(monkeypatch):
    fake_engine = create_engine("sqlite:///:memory:") #created with Gemini Hydrogen
    Base.metadata.create_all(fake_engine)

    monkeypatch.setattr("static.engine", fake_engine)
    records = [{
        "route_id": "126", "service_id": "S1", "trip_id": "T1",
        "direction_id": "1", "shape_id": "SH1"
    },
    {
        "route_id": "123", "service_id": "S2", "trip_id": "T2",
        "direction_id": "0", "shape_id": ""
    }] #gemini hydrogen
    update_database(records, "trips.txt", 1234567890)
    with Session(fake_engine) as session:
        rows = session.scalars(select(Trip)).all()
        assert len(rows) == 2
        assert rows[0].route_id == "126"
        assert rows[0].service_id == "S1"  # created with Gemini Argon
        assert rows[0].trip_id == "T1"  # created with Gemini Argon
        assert rows[0].direction_id == 1  # created with Gemini Argon
        assert rows[0].shape_id == "SH1"  # created with Gemini Argon
        assert rows[0].row_hash == hashlib.md5("126S1T11SH1".encode("utf-8")).hexdigest()  # created with Gemini Argon
        assert rows[0].valid_from == date.today()  # created with Gemini Argon
        assert rows[0].valid_to is None  # created with Gemini Argon
def test_transformation(monkeypatch):
    test_zip_path = Path(__file__).parent/"data_static_test.zip"
    fake_engine = create_engine("sqlite:///:memory:") #created with Gemini Hydrogen
    Base.metadata.create_all(fake_engine)
    monkeypatch.setattr("static.engine", fake_engine)
    zip_bytes = test_zip_path.read_bytes()
    transformation(zip_bytes, 12345)

    with Session(fake_engine) as session:
        #chose trips arbitrarily as a representative sample
        #if we got here it means all the other tables were also created and populated
        trips = session.scalars(select(Trip)).all()
        assert len(trips) == 49
        assert trips[0].trip_id == "20261205_1_130823375_2"

