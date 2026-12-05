from sqlalchemy import Engine, Integer, PrimaryKeyConstraint, String, func, inspect, or_  # fixed with Gemini 4 Carbon
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class TripStopUpdate(Base):
    __tablename__ = "trip_stop_updates"

    # Metadane kursu
    timestamp: Mapped[str] = mapped_column(String(32), nullable=False)
    id: Mapped[str] = mapped_column(String(64), nullable=False)
    route_id: Mapped[str] = mapped_column(String(32), nullable=False)  # fixed with Gemini 4 Carbon
    direction_id: Mapped[int | None] = mapped_column(Integer, nullable=True)  # fixed with Gemini 4 Carbon
    trip_id: Mapped[str] = mapped_column(String(64), nullable=False)
    scheduleRelationship: Mapped[str] = mapped_column(String(32), nullable=False)

    # Pojazd
    tabor_id: Mapped[str | None] = mapped_column(String(32), nullable=True)  # fixed with Gemini 4 Carbon
    label: Mapped[str | None] = mapped_column(String(32), nullable=True)  # fixed with Gemini 4 Carbon
    licensePlate: Mapped[str | None] = mapped_column(String(32), nullable=True)  # fixed with Gemini 4 Carbon

    # Przystanek i prognoza
    stopSequence: Mapped[int | None] = mapped_column(Integer, nullable=True)  # fixed with Gemini 4 Carbon
    stop_id: Mapped[str] = mapped_column(String(64), nullable=False)  # fixed with Gemini 4 Carbon
    arival_time: Mapped[str | None] = mapped_column(String(32), nullable=True)
    arival_delay: Mapped[int | None] = mapped_column(Integer, nullable=True)
    departure_time: Mapped[str | None] = mapped_column(String(32), nullable=True)
    departure_delay: Mapped[int | None] = mapped_column(Integer, nullable=True)
    stop_schedule_relationship: Mapped[str] = mapped_column(String(32), nullable=False)

    __table_args__ = (
        PrimaryKeyConstraint("trip_id", "stop_id", name="pk_trip_stop_updates"),  # fixed with Gemini 4 Carbon
    )


def init_db(engine: Engine) -> None:  # created with Gemini 4 Carbon
    inspector = inspect(engine)  # created with Gemini 4 Carbon
    if inspector.has_table(TripStopUpdate.__tablename__):  # created with Gemini 4 Carbon
        pk_cols = inspector.get_pk_constraint(TripStopUpdate.__tablename__).get("constrained_columns", [])  # created with Gemini 4 Carbon
        cols = {col["name"]: col for col in inspector.get_columns(TripStopUpdate.__tablename__)}  # created with Gemini 4 Carbon
        stop_id_is_str = isinstance(cols.get("stop_id", {}).get("type"), String)  # created with Gemini 4 Carbon
        stop_seq_nullable = cols.get("stopSequence", {}).get("nullable", False)  # created with Gemini 4 Carbon
        if pk_cols != ["trip_id", "stop_id"] or not stop_id_is_str or not stop_seq_nullable:  # created with Gemini 4 Carbon
            TripStopUpdate.__table__.drop(engine)  # created with Gemini 4 Carbon
    Base.metadata.create_all(engine)  # created with Gemini 4 Carbon


def batch_upsert_trip_updates(session: Session, records: list[dict], chunk_size: int = 2000) -> None:
    if not records:
        return

    deduped_records = list(  # created with Gemini 4 Carbon
        {(r["trip_id"], r["stop_id"]): r for r in records if r.get("trip_id") and r.get("stop_id")}.values()  # created with Gemini 4 Carbon
    )  # created with Gemini 4 Carbon
    if not deduped_records:  # created with Gemini 4 Carbon
        return  # created with Gemini 4 Carbon

    for i in range(0, len(deduped_records), chunk_size):  # fixed with Gemini 4 Carbon
        chunk = deduped_records[i : i + chunk_size]  # fixed with Gemini 4 Carbon
        stmt = insert(TripStopUpdate).values(chunk)

        stmt = stmt.on_conflict_do_update(
            index_elements=["trip_id", "stop_id"],  # fixed with Gemini 4 Carbon
            set_={
                "timestamp": stmt.excluded.timestamp,
                "id": stmt.excluded.id,  # created with Gemini 4 Carbon
                "route_id": stmt.excluded.route_id,  # created with Gemini 4 Carbon
                "direction_id": func.coalesce(stmt.excluded.direction_id, TripStopUpdate.direction_id),  # created with Gemini 4 Carbon
                "scheduleRelationship": stmt.excluded.scheduleRelationship,
                "tabor_id": stmt.excluded.tabor_id,
                "label": stmt.excluded.label,
                "licensePlate": stmt.excluded.licensePlate,
                "stopSequence": func.coalesce(stmt.excluded.stopSequence, TripStopUpdate.stopSequence),  # created with Gemini 4 Carbon
                "arival_time": stmt.excluded.arival_time,
                "arival_delay": stmt.excluded.arival_delay,
                "departure_time": stmt.excluded.departure_time,
                "departure_delay": stmt.excluded.departure_delay,
                "stop_schedule_relationship": stmt.excluded.stop_schedule_relationship,
            },
            # Zapisz tylko jeśli faktycznie zmienił się czas, opóźnienie, status lub pojazd
            where=or_(
                TripStopUpdate.arival_time.is_distinct_from(stmt.excluded.arival_time),
                TripStopUpdate.arival_delay.is_distinct_from(stmt.excluded.arival_delay),
                TripStopUpdate.departure_time.is_distinct_from(stmt.excluded.departure_time),
                TripStopUpdate.departure_delay.is_distinct_from(stmt.excluded.departure_delay),
                TripStopUpdate.scheduleRelationship.is_distinct_from(stmt.excluded.scheduleRelationship),
                TripStopUpdate.stop_schedule_relationship.is_distinct_from(stmt.excluded.stop_schedule_relationship),
                TripStopUpdate.tabor_id.is_distinct_from(stmt.excluded.tabor_id),
                TripStopUpdate.label.is_distinct_from(stmt.excluded.label),  # created with Gemini 4 Carbon
                TripStopUpdate.licensePlate.is_distinct_from(stmt.excluded.licensePlate),  # created with Gemini 4 Carbon
            ),
        )
        session.execute(stmt)

    session.commit()
