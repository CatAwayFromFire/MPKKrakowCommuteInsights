import pytest, hashlib
from google.transit import gtfs_realtime_pb2  # created with Gemini Argon
from protobuff import update_database, prepare_data
import protobuff  # created with Gemini Argon
from database.protobuffTemplate import TripStopUpdate, init_db  # created with Gemini Argon
from sqlalchemy import create_engine, delete, select  # modified with Gemini Argon
from testcontainers.community.postgres import PostgresContainer  # created with Gemini Argon
from sqlalchemy.orm import Session



def _add_stop_time_update(  # created with Gemini Argon
    trip_update: gtfs_realtime_pb2.TripUpdate,  # created with Gemini Argon
    stop_sequence: int,  # created with Gemini Argon
    stop_id: str,  # created with Gemini Argon
    arr_delay: int,  # created with Gemini Argon
    arr_time: int,  # created with Gemini Argon
    dep_delay: int,  # created with Gemini Argon
    dep_time: int,  # created with Gemini Argon
) -> None:  # created with Gemini Argon
    stu = trip_update.stop_time_update.add()  # created with Gemini Argon
    stu.stop_sequence = stop_sequence  # created with Gemini Argon
    stu.stop_id = stop_id  # created with Gemini Argon
    stu.arrival.delay = arr_delay  # created with Gemini Argon
    stu.arrival.time = arr_time  # created with Gemini Argon
    stu.departure.delay = dep_delay  # created with Gemini Argon
    stu.departure.time = dep_time  # created with Gemini Argon
    stu.schedule_relationship = gtfs_realtime_pb2.TripUpdate.StopTimeUpdate.SCHEDULED  # created with Gemini Argon


def create_test_protobufs() -> tuple[gtfs_realtime_pb2.FeedMessage, gtfs_realtime_pb2.FeedMessage]:  # created with Gemini Argon
    """
    Create a pair of test FeedMessage objects (pb1, pb2) 15 seconds apart (1794410700 -> 1794410715).

    Test cases covered:
    - (T1, stop '7538'): present only in pb1 (disappears in pb2 after the stop is served).
    - (T1, stop '10872'): present in both, delay changes from 100s to 145s in pb2 (tests UPDATE).
    - (T1, stop '7537'): new terminal stop in pb2 with departure.time=0 (tests INSERT and 0 -> None conversion).
    - (T2, stop '8474'): identical times, delay, and vehicle in pb1 and pb2 (tests skipping redundant writes via WHERE).
    """  # created with Gemini Argon
    pb1 = gtfs_realtime_pb2.FeedMessage()  # created with Gemini Argon
    pb1.header.gtfs_realtime_version = "2.0"  # created with Gemini Argon
    pb1.header.timestamp = 1794410700  # created with Gemini Argon

    e1_pb1 = pb1.entity.add()  # created with Gemini Argon
    e1_pb1.id = "trip_1"  # created with Gemini Argon
    e1_pb1.trip_update.trip.trip_id = "T1"  # created with Gemini Argon
    e1_pb1.trip_update.trip.route_id = "126"  # created with Gemini Argon
    e1_pb1.trip_update.trip.direction_id = 1  # created with Gemini Argon
    e1_pb1.trip_update.vehicle.id = "PA147"  # created with Gemini Argon
    _add_stop_time_update(
        trip_update=e1_pb1.trip_update,
        stop_sequence=10,
        stop_id="7538",
        arr_delay=100,
        arr_time=1794410800,
        dep_delay=100,
        dep_time=1794410800,
    )  # created with Gemini Argon
    _add_stop_time_update(
        trip_update=e1_pb1.trip_update,
        stop_sequence=11,
        stop_id="10872",
        arr_delay=100,
        arr_time=1794410860,
        dep_delay=100,
        dep_time=1794410860,
    )  # created with Gemini Argon

    e2_pb1 = pb1.entity.add()  # created with Gemini Argon
    e2_pb1.id = "trip_2"  # created with Gemini Argon
    e2_pb1.trip_update.trip.trip_id = "T2"  # created with Gemini Argon
    e2_pb1.trip_update.trip.route_id = "139"  # created with Gemini Argon
    e2_pb1.trip_update.trip.direction_id = 0  # created with Gemini Argon
    e2_pb1.trip_update.vehicle.id = "PU901"  # created with Gemini Argon
    _add_stop_time_update(
        trip_update=e2_pb1.trip_update,
        stop_sequence=5,
        stop_id="8474",
        arr_delay=20,
        arr_time=1794410900,
        dep_delay=20,
        dep_time=1794410900,
    )  # created with Gemini Argon

    pb2 = gtfs_realtime_pb2.FeedMessage()  # created with Gemini Argon
    pb2.header.gtfs_realtime_version = "2.0"  # created with Gemini Argon
    pb2.header.timestamp = 1794410715  # created with Gemini Argon

    e1_pb2 = pb2.entity.add()  # created with Gemini Argon
    e1_pb2.id = "trip_1"  # created with Gemini Argon
    e1_pb2.trip_update.trip.trip_id = "T1"  # created with Gemini Argon
    e1_pb2.trip_update.trip.route_id = "126"  # created with Gemini Argon
    e1_pb2.trip_update.trip.direction_id = 1  # created with Gemini Argon
    e1_pb2.trip_update.vehicle.id = "PA147"  # created with Gemini Argon
    _add_stop_time_update(
        trip_update=e1_pb2.trip_update,
        stop_sequence=11,
        stop_id="10872",
        arr_delay=145,
        arr_time=1794410905,
        dep_delay=145,
        dep_time=1794410905,
    )  # created with Gemini Argon
    _add_stop_time_update(
        trip_update=e1_pb2.trip_update,
        stop_sequence=12,
        stop_id="7537",
        arr_delay=145,
        arr_time=1794410965,
        dep_delay=0,
        dep_time=0,
    )  # created with Gemini Argon

    e2_pb2 = pb2.entity.add()  # created with Gemini Argon
    e2_pb2.id = "trip_2"  # created with Gemini Argon
    e2_pb2.trip_update.trip.trip_id = "T2"  # created with Gemini Argon
    e2_pb2.trip_update.trip.route_id = "139"  # created with Gemini Argon
    e2_pb2.trip_update.trip.direction_id = 0  # created with Gemini Argon
    e2_pb2.trip_update.vehicle.id = "PU901"  # created with Gemini Argon
    _add_stop_time_update(
        trip_update=e2_pb2.trip_update,
        stop_sequence=5,
        stop_id="8474",
        arr_delay=20,
        arr_time=1794410900,
        dep_delay=20,
        dep_time=1794410900,
    )  # created with Gemini Argon

    return pb1, pb2  # created with Gemini Argon

@pytest.fixture(scope="module")  # created with Gemini Argon
def postgres_engine():  # created with Gemini Argon
    # Startuje jeden kontener Postgresa na wszystkie testy w tym pliku
    with PostgresContainer("postgres:16-alpine") as postgres:  # created with Gemini Argon
        test_engine = create_engine(postgres.get_connection_url())  # created with Gemini Argon
        init_db(test_engine)  # created with Gemini Argon

        yield test_engine  # created with Gemini Argon

        test_engine.dispose()  # created with Gemini Argon


@pytest.fixture(scope="function")  # created with Gemini Argon
def clean_protobuff_db(postgres_engine, monkeypatch):  # created with Gemini Argon
    # Podmienia globalny engine i flagę inicjalizacji w module protobuff
    monkeypatch.setattr(protobuff, "engine", postgres_engine)  # created with Gemini Argon
    monkeypatch.setattr(protobuff, "_db_initialized", True)  # created with Gemini Argon

    yield postgres_engine  # created with Gemini Argon

    # Czyści wiersze po każdym teście bez ubijania kontenera
    with postgres_engine.begin() as conn:  # created with Gemini Argon
        conn.execute(delete(TripStopUpdate))  # created with Gemini Argon

def test_update_database(clean_protobuff_db):
    pb1, pb2 = create_test_protobufs()
    prepare_data(pb1)
    with Session(clean_protobuff_db) as session:
        rows = session.scalars(select(TripStopUpdate))
        rows_by_key = {(r.trip_id, r.stop_id) : r for r in rows}
        assert len(rows_by_key) == 3
        assert rows_by_key[("T1", "7538")].arival_time == '1794410800' #randomly chosen query
    prepare_data(pb2)
    with Session(clean_protobuff_db) as session:
        rows = session.scalars(select(TripStopUpdate))
        rows_by_key = {(r.trip_id, r.stop_id) : r for r in rows}
        assert len(rows_by_key) == 4
        assert str(rows_by_key[("T1", "7538")].arival_time) == '1794410800' #does a value that was not in new data stay?
        assert str(rows_by_key[("T1", "10872")].arival_delay) == '145' #does a value that was in both data get updated?
        assert rows_by_key[("T1", "7537")].departure_time is None #does a last stop in a course get correctly handled? Also, is this new record added?
        assert str(rows_by_key[("T2", "8474")].timestamp) == '1794410700' #are redundant records correctly skipped? 
