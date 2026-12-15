from fastapi import FastAPI, Query  # created with Gemini 4 Carbon
import psycopg
from dotenv import load_dotenv
import os

from apiFunctions import ApiFetcher

load_dotenv()
apifetcher = ApiFetcher(f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_IP')}/{os.getenv('POSTGRES_DB')}")
app = FastAPI(  # created with Gemini 4 Carbon
    title="MPK Kraków Commute Insights API",  # created with Gemini 4 Carbon
    description="REST API aplikacji jaksiespoznie.pl (MPK Kraków Commute Insights).",  # created with Gemini 4 Carbon
    version="1.0.0",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/lines",  # created with Gemini 4 Carbon
    tags=["Core"],  # created with Gemini 4 Carbon
    summary="Lista wszystkich linii autobusowych i tramwajowych",  # created with Gemini 4 Carbon
    description="Zwraca wszystkie dostępne linie z podziałem na autobusy i tramwaje.",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_lines():  # created with Gemini 4 Carbon
    return apifetcher.lines()


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/directions",  # created with Gemini 4 Carbon
    tags=["Core"],  # created with Gemini 4 Carbon
    summary="Kierunki kursowania dla wybranej linii",  # created with Gemini 4 Carbon
    description="Zwraca dostępne kierunki jazdy dla podanej linii.",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_directions(  # created with Gemini 4 Carbon
    line: str = Query(..., description='Numer/oznaczenie linii (np. "126")'),  # created with Gemini 4 Carbon
):  # created with Gemini 4 Carbon
    return apifetcher.directions(str(line))


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/stops",  # created with Gemini 4 Carbon
    tags=["Core"],  # created with Gemini 4 Carbon
    summary="Lista przystanków dla linii i kierunku",  # created with Gemini 4 Carbon
    description="Zwraca listę przystanków obsługiwanych przez daną linię w wybranym kierunku (w kolejności trasy).",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_stops(  # created with Gemini 4 Carbon
    line: str = Query(..., description="Oznaczenie linii"),  # created with Gemini 4 Carbon
    direction: str = Query(..., description="Kierunek (lub direction_id)"),  # created with Gemini 4 Carbon
):  # created with Gemini 4 Carbon
    return apifetcher.stops(str(line),str(direction))


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/trips",  # created with Gemini 4 Carbon
    tags=["Core"],  # created with Gemini 4 Carbon
    summary="Kursy z danego przystanku",  # created with Gemini 4 Carbon
    description="Zwraca listę kursów (godzina rozkładowa i identyfikator kursu) odjeżdżających z wybranego przystanku.",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_trips(  # created with Gemini 4 Carbon
    line: str = Query(..., description="Oznaczenie linii"),  # created with Gemini 4 Carbon
    direction: str = Query(..., description="Kierunek kursu"),  # created with Gemini 4 Carbon
    stop: str = Query(..., description="nazwa przystanku"),  # created with Gemini 4 Carbon
):  # created with Gemini 4 Carbon
    return apifetcher.trips(str(line),str(direction),str(stop))


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/delays",  # created with Gemini 4 Carbon
    tags=["Core"],  # created with Gemini 4 Carbon
    summary="Historia opóźnień konkretnego kursu na przystanku",  # created with Gemini 4 Carbon
    description="Zwraca historyczne opóźnienia konkretnego kursu na danym przystanku z określonej liczby dni wstecz (depth).",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_delays(  # created with Gemini 4 Carbon
    trip_id: str = Query(..., description="Identyfikator kursu GTFS"),  # created with Gemini 4 Carbon
    stop: str = Query(..., description="Identyfikator przystanku (stop_id)"),  # created with Gemini 4 Carbon
    depth: int = Query(14, description="Głębokość historii (np. liczba ostatnich dni)"),  # created with Gemini 4 Carbon
):  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/average_delays",  # created with Gemini 4 Carbon
    tags=["Core"],  # created with Gemini 4 Carbon
    summary="Średnie opóźnienia z całego dnia",  # created with Gemini 4 Carbon
    description="Zwraca średnie opóźnienie w zależności od planowanej godziny kursu w ciągu całego dnia (dane do wykresu dobowego).",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_average_delays(  # created with Gemini 4 Carbon
    line: str = Query(..., description="Oznaczenie linii"),  # created with Gemini 4 Carbon
    direction: str = Query(..., description="Kierunek kursu"),  # created with Gemini 4 Carbon
    stop: str = Query(..., description="Identyfikator przystanku"),  # created with Gemini 4 Carbon
):  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/current",  # created with Gemini 4 Carbon
    tags=["Core"],  # created with Gemini 4 Carbon
    summary="Bieżąca pozycja GPS pojazdu i przewidywane opóźnienie",  # created with Gemini 4 Carbon
    description="Zwraca aktualny stan wybranego kursu: współrzędne GPS pojazdu, przewidywane opóźnienie oraz przewidywany czas przyjazdu na przystanek.",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_current(  # created with Gemini 4 Carbon
    trip_id: str = Query(..., description="Identyfikator aktywnego kursu"),  # created with Gemini 4 Carbon
    stop: str = Query(..., description="Identyfikator przystanku"),  # created with Gemini 4 Carbon
):  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/visualizations/heatmap_old",  # created with Gemini 4 Carbon
    tags=["Visualizations"],  # created with Gemini 4 Carbon
    summary="Historyczna mapa ciepła opóźnień",  # created with Gemini 4 Carbon
    description="Zwraca historyczną mapę ciepła opóźnień dla wybranej godziny w postaci macierzy 2D.",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_heatmap_old(  # created with Gemini 4 Carbon
    hour: int = Query(..., ge=0, le=23, description="Godzina doby (0–23), dla której generowana jest siatka opóźnień"),  # created with Gemini 4 Carbon
):  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/api/v1/visualizations/heatmap_now",  # created with Gemini 4 Carbon
    tags=["Visualizations"],  # created with Gemini 4 Carbon
    summary="Bieżąca mapa opóźnień w czasie rzeczywistym",  # created with Gemini 4 Carbon
    description="Zwraca bieżącą mapę opóźnień w czasie rzeczywistym dla aktualnie kursujących pojazdów jako zbiór trójek (longitude, latitude, delay).",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_heatmap_now():  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/health",  # created with Gemini 4 Carbon
    tags=["Operational"],  # created with Gemini 4 Carbon
    summary="Kubernetes livenessProbe",  # created with Gemini 4 Carbon
    description="Sprawdza, czy proces API żyje.",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def health_check():  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/ready",  # created with Gemini 4 Carbon
    tags=["Operational"],  # created with Gemini 4 Carbon
    summary="Kubernetes readinessProbe",  # created with Gemini 4 Carbon
    description="Sprawdza, czy API ma połączenie z PostgreSQL i Qdrant.",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def readiness_check():  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon


@app.get(  # created with Gemini 4 Carbon
    "/metrics",  # created with Gemini 4 Carbon
    tags=["Operational"],  # created with Gemini 4 Carbon
    summary="Metryki Prometheus",  # created with Gemini 4 Carbon
    description="Zwraca metryki w formacie Prometheus (czasy odpowiedzi, liczba błędów, opóźnienie feedu).",  # created with Gemini 4 Carbon
)  # created with Gemini 4 Carbon
def get_metrics():  # created with Gemini 4 Carbon
    pass  # created with Gemini 4 Carbon

