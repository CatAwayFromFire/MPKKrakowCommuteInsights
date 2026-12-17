# MPK Kraków Commute Insights (`jaksiespoznie.pl`)

System analityczny badający punktualność komunikacji miejskiej w Krakowie na podstawie otwartych danych ZTP Kraków (`gtfs.ztp.krakow.pl`).

## Funkcjonalności

- **Kolektor GTFS Static (`backend/app/dataColector/static.py`):** pobieranie archiwum `GTFS_KRK_A.zip`, przetwarzanie w pamięci oraz zapis rozkładów jazdy (`routes`, `trips`, `stops`, `stop_times`, `calendar`, `calendar_dates`, `shapez`) z wersjonowaniem rekordów (`row_hash`, `valid_from`, `valid_to`).
- **Kolektor GTFS-Realtime (`backend/app/dataColector/protobuff.py`):** cykliczne pobieranie strumienia `TripUpdates_A.pb` z obsługą `ETag` oraz masowy `UPSERT` prognoz i opóźnień do tabeli `trip_stop_updates`.
- **REST API (`backend/app/api/api.py`):** serwis FastAPI udostępniający obecnie podstawowe zapytania o linie (`/api/v1/lines`), kierunki (`/api/v1/directions`), przystanki (`/api/v1/stops`) i kursy (`/api/v1/trips`), a także szkielety docelowych endpointów analitycznych i operacyjnych (szczegóły w [API.md](API.md) i [ARCHITECTURE.md](ARCHITECTURE.md)).

## Wymagania i konfiguracja (`.env`)

- **Zalecane uruchomienie:** Docker oraz Docker Compose
- **Uruchomienie lokalne:** Python 3.12+ oraz PostgreSQL 16

W katalogu głównym utwórz plik `.env` ze zmiennymi połączenia z bazą danych:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=mpk_insights
POSTGRES_IP=localhost
```

*(W środowisku Docker Compose zmienna `POSTGRES_IP=db` jest nadpisywana automatycznie dla kontenerów `collector` i `api`.)*

## Budowanie i uruchomienie

### Z gotowych obrazów kontenerów (GHCR)

Dla każdego wydania oznaczonego tagiem `vX.Y.Z` pipeline buduje i publikuje obrazy kontenerów w GitHub Container Registry (GHCR) oraz tworzy wydanie w **GitHub Releases** z gotową paczką uruchomieniową `mpk-krakow-commute-insights-vX.Y.Z.tar.gz` (zawierającą `docker-compose.yml`, `.env.example` i `README.md`).

**Najprostsze uruchomienie z paczki wydania (GitHub Releases):**
```bash
tar -xzf mpk-krakow-commute-insights-v0.1.0.tar.gz
cd mpk-krakow-commute-insights-v0.1.0
cp .env.example .env
docker compose up -d
```

**Ręczne pobranie obrazów z GHCR:**
- `ghcr.io/catawayfromfire/mpkkrakowcommuteinsights-data_collector:<wersja>`
- `ghcr.io/catawayfromfire/mpkkrakowcommuteinsights-api:<wersja>`

*(Jeśli obrazy w GHCR są prywatne, zaloguj się wcześniej poleceniem `docker login ghcr.io` przy użyciu GitHub PAT z uprawnieniem `read:packages`.)*

1. Pobierz obrazy dla wybranej wersji (np. `v0.1.0`, zamieniając tag na dowolne inne wydanie `vX.Y.Z`):
   ```bash
   docker pull ghcr.io/catawayfromfire/mpkkrakowcommuteinsights-data_collector:v0.1.0
   docker pull ghcr.io/catawayfromfire/mpkkrakowcommuteinsights-api:v0.1.0
   ```
2. W katalogu z plikiem `.env` utwórz `docker-compose.yml` korzystający z pobranych obrazów:
   ```yaml
   services:
     db:
       image: postgres:16-alpine
       container_name: app_postgres
       restart: unless-stopped
       env_file:
         - .env
       ports:
         - "127.0.0.1:5432:5432"
       volumes:
         - postgres_data:/var/lib/postgresql/data
       networks:
         - app_network
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
         interval: 10s
         timeout: 5s
         retries: 5

     collector:
       image: ghcr.io/catawayfromfire/mpkkrakowcommuteinsights-data_collector:v0.1.0
       env_file:
         - .env
       environment:
         - POSTGRES_IP=db
       depends_on:
         db:
           condition: service_healthy
       restart: unless-stopped
       networks:
         - app_network

     api:
       image: ghcr.io/catawayfromfire/mpkkrakowcommuteinsights-api:v0.1.0
       env_file:
         - .env
       environment:
         - POSTGRES_IP=db
       depends_on:
         db:
           condition: service_healthy
       ports:
         - "127.0.0.1:8000:8000"
       restart: unless-stopped
       networks:
         - app_network

   volumes:
     postgres_data:

   networks:
     app_network:
       driver: bridge
   ```
3. Uruchom cały stos:
   ```bash
   docker compose up -d
   ```
   API będzie dostępne pod adresem `http://127.0.0.1:8000`, a dokumentacja Swagger UI pod `http://127.0.0.1:8000/docs`.

### Ze źródeł przez Docker Compose (zalecane podczas developmentu)

```bash
docker compose up --build
```

Po uruchomieniu API jest dostępne pod adresem `http://127.0.0.1:8000`, a automatyczna dokumentacja Swagger UI pod `http://127.0.0.1:8000/docs`.

### Lokalnie (Python 3.12+)

1. Utwórz środowisko wirtualne i zainstaluj zależności:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Uruchom kolektory danych z katalogu `backend/app/dataColector`:
   ```bash
   python -m static
   python -m protobuff
   ```
3. Uruchom API z katalogu `backend/app/api`:
   ```bash
   fastapi run api.py
   ```

## Uruchamianie testów

Testy jednostkowe i integracyjne uruchamia się jednym poleceniem z katalogu głównego repozytorium:

```bash
pytest -v
```

*(Uwaga: testy w `backend/app/test/test_protobuff.py` korzystają z `testcontainers` i wymagają działającego demona Docker.)*

## Diagram klas

```mermaid
classDiagram
    class DeclarativeBase
    class StaticBase {
        <<DeclarativeBase>>
    }
    class ProtobuffBase {
        <<DeclarativeBase>>
    }
    class VersionedMixin {
        +int id
        +str row_hash
        +date valid_from
        +date valid_to
    }
    class Route {
        +str route_id
        +str route_short_name
        +int route_type
    }
    class StopTime {
        +str trip_id
        +str stop_id
        +int stop_sequence
    }
    class CalendarDate {
        +str service_id
        +str date
        +int exception_type
    }
    class Calendar {
        +str service_id
        +str start_date
        +str end_date
    }
    class Stop {
        +str stop_id
        +str stop_name
        +float stop_lat
        +float stop_lon
    }
    class Shapez {
        +str shape_id
        +float shape_pt_lat
        +float shape_pt_lon
        +int shape_pt_sequence
    }
    class Trip {
        +str trip_id
        +str route_id
        +str service_id
    }
    class TripStopUpdate {
        +str trip_id
        +str stop_id
        +str timestamp
        +int arival_delay
        +int departure_delay
    }
    class ApiFetcher {
        +str dbAddress
        +lines()
        +directions(line)
        +stops(line, trip_headsign)
        +trips(line, trip_headsign, stop_name)
    }

    DeclarativeBase <|-- StaticBase
    DeclarativeBase <|-- ProtobuffBase
    VersionedMixin <|-- Route
    StaticBase <|-- Route
    VersionedMixin <|-- StopTime
    StaticBase <|-- StopTime
    VersionedMixin <|-- CalendarDate
    StaticBase <|-- CalendarDate
    VersionedMixin <|-- Calendar
    StaticBase <|-- Calendar
    VersionedMixin <|-- Stop
    StaticBase <|-- Stop
    VersionedMixin <|-- Shapez
    StaticBase <|-- Shapez
    VersionedMixin <|-- Trip
    StaticBase <|-- Trip
    ProtobuffBase <|-- TripStopUpdate
```

## Mapa koncepcji obiektowych

| Koncepcja | Klasy i pliki | Uzasadnienie |
| :--- | :--- | :--- |
| Dziedziczenie | `VersionedMixin`, `Base`, `Route`, `StopTime`, `CalendarDate`, `Calendar`, `Stop`, `Shapez`, `Trip` w `backend/app/dataColector/database/staticTemplate.py`; `Base`, `TripStopUpdate` w `backend/app/dataColector/database/protobuffTemplate.py` | Wspólna klasa bazowa `VersionedMixin` eliminuje powielanie kolumn wersjonowania SCD Type 2 (`id`, `row_hash`, `valid_from`, `valid_to`) we wszystkich 7 tabelach słownikowych GTFS Static, a dziedziczenie po `Base` (`DeclarativeBase`) integruje modele z ORM SQLAlchemy. |

*Planowane na kolejne wersje pośrednie (`v0.2.0` / `v1.0.0`): wprowadzenie klasy abstrakcyjnej dla kolektorów (Abstrakcja i Polimorfizm), hermetyzacja stanu w klasach domenowych/API oraz własne wyjątki domenowe (Obsługa błędów).*

## Rejestr użycia LLM

Szczegółowy wykaz plików i fragmentów tworzonych lub modyfikowanych przy pomocy modeli LLM znajduje się w dokumencie [docs/LLM_USAGE.md](docs/LLM_USAGE.md). Wszystkie nowe commity korzystające z pomocy LLM zawierają w stopce wpis w formacie `LLM: <narzędzie>; <opis>`.
