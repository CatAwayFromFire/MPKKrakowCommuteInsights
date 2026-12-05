import os
import time

from dotenv import load_dotenv
from google.protobuf.json_format import MessageToDict
from google.transit import gtfs_realtime_pb2
import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

try:  # created with Gemini 4 Carbon
    from database.protobuffTemplate import Base, TripStopUpdate, batch_upsert_trip_updates, init_db  # fixed with Gemini 4 Carbon
except ModuleNotFoundError:  # created with Gemini 4 Carbon
    from backend.app.dataColector.database.protobuffTemplate import Base, TripStopUpdate, batch_upsert_trip_updates, init_db  # created with Gemini 4 Carbon

FEED_URL = "https://gtfs.ztp.krakow.pl/TripUpdates_A.pb"  # created with Gemini 4 Carbon
POLL_INTERVAL_SECONDS = 15  # created with Gemini 4 Carbon



dataTemplate = {
    "timestamp": "",
    "id": "",
    "route_id": "",  # fixed with Gemini 4 Carbon
    "direction_id": None,  # fixed with Gemini 4 Carbon
    "trip_id": "",
    "scheduleRelationship": "",
    "tabor_id": None,  # fixed with Gemini 4 Carbon
    "label": None,  # fixed with Gemini 4 Carbon
    "licensePlate": None,  # fixed with Gemini 4 Carbon
    "stopSequence": None,  # fixed with Gemini 4 Carbon
    "stop_id": "",  # fixed with Gemini 4 Carbon
    "arival_time": None,  # fixed with Gemini 4 Carbon
    "arival_delay": None,  # fixed with Gemini 4 Carbon
    "departure_time": None,  # fixed with Gemini 4 Carbon
    "departure_delay": None,  # fixed with Gemini 4 Carbon
    "stop_schedule_relationship": "",
}

load_dotenv()
engine = create_engine(
    f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_IP')}/{os.getenv('POSTGRES_DB')}",
    pool_pre_ping=True,  # created with Gemini 4 Carbon
)
_db_initialized = False  # created with Gemini 4 Carbon


def update_database(records: list[dict]) -> None:
    global engine, _db_initialized  # fixed with Gemini 4 Carbon
    if not _db_initialized:  # created with Gemini 4 Carbon
        init_db(engine)  # created with Gemini 4 Carbon
        _db_initialized = True  # created with Gemini 4 Carbon
    with Session(engine) as session:
        batch_upsert_trip_updates(session, records)


# TODO:
# poprawic aby nie uzywac messageToDict tylko operowac na bitach, szybsze
def prepare_data(feed: gtfs_realtime_pb2.FeedMessage) -> None:
    message = MessageToDict(feed)
    timestamp = str(message.get("header", {}).get("timestamp") or int(time.time()))  # fixed with Gemini 4 Carbon
    records_by_key: dict[tuple[str, str], dict] = {}  # created with Gemini 4 Carbon

    for entity in message.get("entity", []):  # fixed with Gemini 4 Carbon
        trip_update = entity.get("tripUpdate")  # fixed with Gemini 4 Carbon
        if not trip_update:  # created with Gemini 4 Carbon
            continue  # created with Gemini 4 Carbon

        trip = trip_update.get("trip", {})  # fixed with Gemini 4 Carbon
        vehicle = trip_update.get("vehicle", {})  # fixed with Gemini 4 Carbon

        trip_id = str(trip.get("tripId", "")).strip()  # created with Gemini 4 Carbon
        if not trip_id:  # created with Gemini 4 Carbon
            continue  # created with Gemini 4 Carbon

        raw_dir = trip.get("directionId")  # created with Gemini 4 Carbon
        try:  # created with Gemini 4 Carbon
            direction_id = int(raw_dir) if raw_dir is not None else None  # fixed with Gemini 4 Carbon
        except (ValueError, TypeError):  # created with Gemini 4 Carbon
            direction_id = None  # fixed with Gemini 4 Carbon

        seen_stops_in_entity: set[str] = set()  # created with Gemini 4 Carbon

        for stop in trip_update.get("stopTimeUpdate", []):  # fixed with Gemini 4 Carbon
            stop_id = str(stop.get("stopId", "")).strip()  # fixed with Gemini 4 Carbon
            if not stop_id or stop_id in seen_stops_in_entity:  # created with Gemini 4 Carbon
                continue  # created with Gemini 4 Carbon
            seen_stops_in_entity.add(stop_id)  # created with Gemini 4 Carbon

            record = dataTemplate.copy()
            record["timestamp"] = timestamp
            record["id"] = str(entity.get("id", ""))  # fixed with Gemini 4 Carbon
            record["route_id"] = str(trip.get("routeId", ""))  # fixed with Gemini 4 Carbon
            record["direction_id"] = direction_id  # fixed with Gemini 4 Carbon
            record["trip_id"] = trip_id  # fixed with Gemini 4 Carbon
            record["scheduleRelationship"] = trip.get("scheduleRelationship", "SCHEDULED")  # fixed with Gemini 4 Carbon

            record["tabor_id"] = vehicle.get("id")  # fixed with Gemini 4 Carbon
            record["label"] = vehicle.get("label")  # fixed with Gemini 4 Carbon
            record["licensePlate"] = vehicle.get("licensePlate")  # fixed with Gemini 4 Carbon

            raw_seq = stop.get("stopSequence")  # created with Gemini 4 Carbon
            try:  # created with Gemini 4 Carbon
                record["stopSequence"] = int(raw_seq) if raw_seq is not None else None  # fixed with Gemini 4 Carbon
            except (ValueError, TypeError):  # created with Gemini 4 Carbon
                record["stopSequence"] = None  # fixed with Gemini 4 Carbon

            record["stop_id"] = stop_id  # fixed with Gemini 4 Carbon

            arrival = stop.get("arrival", {})  # fixed with Gemini 4 Carbon
            departure = stop.get("departure", {})  # fixed with Gemini 4 Carbon

            arr_time = arrival.get("time")  # created with Gemini 4 Carbon
            arr_has_valid_time = bool(arr_time and arr_time != "0")  # created with Gemini 4 Carbon
            record["arival_time"] = str(arr_time) if arr_has_valid_time else None  # fixed with Gemini 4 Carbon
            raw_arr_delay = arrival.get("delay")  # created with Gemini 4 Carbon
            record["arival_delay"] = (  # fixed with Gemini 4 Carbon
                int(raw_arr_delay) if raw_arr_delay is not None and (arr_has_valid_time or arr_time is None) else None  # fixed with Gemini 4 Carbon
            )  # fixed with Gemini 4 Carbon

            dep_time = departure.get("time")  # created with Gemini 4 Carbon
            dep_has_valid_time = bool(dep_time and dep_time != "0")  # created with Gemini 4 Carbon
            record["departure_time"] = str(dep_time) if dep_has_valid_time else None  # fixed with Gemini 4 Carbon
            raw_dep_delay = departure.get("delay")  # created with Gemini 4 Carbon
            record["departure_delay"] = (  # fixed with Gemini 4 Carbon
                int(raw_dep_delay) if raw_dep_delay is not None and (dep_has_valid_time or dep_time is None) else None  # fixed with Gemini 4 Carbon
            )  # fixed with Gemini 4 Carbon

            record["stop_schedule_relationship"] = stop.get("scheduleRelationship", "SCHEDULED")  # fixed with Gemini 4 Carbon

            records_by_key[(trip_id, stop_id)] = record  # created with Gemini 4 Carbon

    update_database(list(records_by_key.values()))  # fixed with Gemini 4 Carbon


def main() -> None:  # created with Gemini 4 Carbon
    global _db_initialized  # created with Gemini 4 Carbon
    init_db(engine)  # created with Gemini 4 Carbon
    _db_initialized = True  # created with Gemini 4 Carbon

    etag: str | None = None  # created with Gemini 4 Carbon
    last_timestamp: int | None = None  # created with Gemini 4 Carbon

    with httpx.Client(timeout=15.0) as client:  # created with Gemini 4 Carbon
        while True:  # fixed with Gemini 4 Carbon
            try:  # created with Gemini 4 Carbon
                headers = {"If-None-Match": etag} if etag else {}  # created with Gemini 4 Carbon
                r = client.get(FEED_URL, headers=headers)  # fixed with Gemini 4 Carbon

                if r.status_code == 304:  # created with Gemini 4 Carbon
                    print("No updates available")  # created with Gemini 4 Carbon
                else:  # created with Gemini 4 Carbon
                    r.raise_for_status()  # created with Gemini 4 Carbon
                    current_etag = r.headers.get("ETag")  # fixed with Gemini 4 Carbon
                    if etag is not None and current_etag is not None and current_etag == etag:  # fixed with Gemini 4 Carbon
                        print("No updates available")  # fixed with Gemini 4 Carbon
                    else:  # created with Gemini 4 Carbon
                        feed = gtfs_realtime_pb2.FeedMessage()  # fixed with Gemini 4 Carbon
                        feed.ParseFromString(r.content)  # fixed with Gemini 4 Carbon
                        feed_ts = feed.header.timestamp  # created with Gemini 4 Carbon
                        if last_timestamp is None or feed_ts != last_timestamp:  # fixed with Gemini 4 Carbon
                            prepare_data(feed)  # fixed with Gemini 4 Carbon
                            last_timestamp = feed_ts  # created with Gemini 4 Carbon
                            print("Updated database")
                        else:  # created with Gemini 4 Carbon
                            print("No updates available")  # created with Gemini 4 Carbon
                    if current_etag is not None:  # created with Gemini 4 Carbon
                        etag = current_etag  # fixed with Gemini 4 Carbon
            except httpx.HTTPError as exc:  # created with Gemini 4 Carbon
                print(f"HTTP error while fetching feed: {exc}")  # created with Gemini 4 Carbon
            except Exception as exc:  # created with Gemini 4 Carbon
                print(f"Error while processing feed: {exc}")  # created with Gemini 4 Carbon

            time.sleep(POLL_INTERVAL_SECONDS)  # fixed with Gemini 4 Carbon


if __name__ == "__main__":  # created with Gemini 4 Carbon
    main()  # created with Gemini 4 Carbon
