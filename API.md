# Specyfikacja API — `jaksiespoznie.pl` (MPK Kraków Commute Insights)

Dokument opisuje projekt warstwy REST API aplikacji **MPK Kraków Commute Insights**.

- **Base URL (core):** `https://jaksiespoznie.pl/api/v1` *(uwaga: ujednolicić domenę `.pl` vs `.com`)*
- **Base URL (visualizations):** `https://jaksiespoznie.pl/api/v1/visualizations`
- **Format danych:** `application/json` (UTF-8)
- **Docelowy framework:** FastAPI (automatyczna dokumentacja OpenAPI / Swagger pod `/docs`)

---

## 1. Przegląd Endpointów (Core API)

| # | Metoda | Ścieżka (propozycja REST) | Parametry | Cel |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `GET` | `/api/v1/lines` | — | Lista wszystkich linii autobusowych i tramwajowych |
| 2 | `GET` | `/api/v1/directions` | `line` | Kierunki kursowania dla wybranej linii |
| 3 | `GET` | `/api/v1/stops` | `line`, `direction` | Lista przystanków dla linii i kierunku |
| 4 | `GET` | `/api/v1/trips` | `line`, `direction`, `stop` | Kursy (godziny odjazdu + `trip_id`) z danego przystanku |
| 5 | `GET` | `/api/v1/delays` | `trip_id`, `stop`, `depth` | Historia opóźnień konkretnego kursu na przystanku |
| 6 | `GET` | `/api/v1/average_delays` | `line`, `direction`, `stop` | Średnie opóźnienia z całego dnia (pod wykres godzinowy) |
| 7 | `GET` | `/api/v1/current` | `trip_id`, `stop` | Bieżąca pozycja GPS pojazdu i przewidywane opóźnienie/przyjazd |

---

## 2. Szczegóły Endpointów — Core (`/api/v1`)

### 2.1. `GET /api/v1/lines`
Zwraca wszystkie dostępne linie z podziałem na autobusy i tramwaje.

**Odpowiedź (`200 OK`):**
```json
{
  "lines_bus": ["126", "139", "179", "502"],
  "lines_tram": ["1", "4", "8", "52"]
}
```

---

### 2.2. `GET /api/v1/directions`
Zwraca dostępne kierunki jazdy dla podanej linii.

**Parametry zapytania (Query Params):**
| Parametr | Typ | Wymagany | Opis |
| :--- | :--- | :--- | :--- |
| `line` | `string` | Tak | Numer/oznaczenie linii (np. `"126"`) |

*Przykład:* `GET /api/v1/directions?line=126`

**Odpowiedź (`200 OK`):**
```json
{
  "directions": ["Bronowice Małe", "Os. Podwawelskie"]
}
```

---

### 2.3. `GET /api/v1/stops`
Zwraca listę przystanków obsługiwanych przez daną linię w wybranym kierunku (w kolejności trasy).

**Parametry zapytania (Query Params):**
| Parametr | Typ | Wymagany | Opis |
| :--- | :--- | :--- | :--- |
| `line` | `string` | Tak | Oznaczenie linii |
| `direction` | `string` | Tak | Kierunek (lub `direction_id`) |

*Przykład:* `GET /api/v1/stops?line=126&direction=Bronowice%20Ma%C5%82e`

**Odpowiedź (`200 OK`):**
```json
{
  "stops": ["Rondo Grunwaldzkie", "Jubilat", "Czarnowiejska"]
}
```

---

### 2.4. `GET /api/v1/trips`
Zwraca listę kursów (godzina rozkładowa i identyfikator kursu) odjeżdżających z wybranego przystanku.

**Parametry zapytania (Query Params):**
| Parametr | Typ | Wymagany | Opis |
| :--- | :--- | :--- | :--- |
| `line` | `string` | Tak | Oznaczenie linii |
| `direction` | `string` | Tak | Kierunek kursu |
| `stop` | `string` | Tak | Identyfikator lub nazwa przystanku |

*Przykład:* `GET /api/v1/trips?line=126&direction=0&stop=7538`

**Odpowiedź (`200 OK`) — szkic oryginalny:**
```json
{
  "trips": [
    { "07:45": "20261109_3_130095198_13" },
    { "08:05": "20261109_3_130095199_14" }
  ]
}
```

---

### 2.5. `GET /api/v1/delays`
Zwraca historyczne opóźnienia konkretnego kursu na danym przystanku z określonej liczby dni wstecz (`depth`).

**Parametry zapytania (Query Params):**
| Parametr | Typ | Wymagany | Opis |
| :--- | :--- | :--- | :--- |
| `trip_id` | `string` | Tak | Identyfikator kursu GTFS |
| `stop` | `string` | Tak | Identyfikator przystanku (`stop_id`) |
| `depth` | `integer` | Tak (lub default np. `14`) | Głębokość historii (np. liczba ostatnich dni) |

*Przykład:* `GET /api/v1/delays?trip_id=20261109_3_130095198_13&stop=7538&depth=14`

**Odpowiedź (`200 OK`) — szkic oryginalny:**
```json
{
  "delays": [
    { "2026-11-24": 103 },
    { "2026-11-25": 45 },
    { "2026-11-26": -12 }
  ]
}
```

---

### 2.6. `GET /api/v1/average_delays`
Zwraca średnie opóźnienie w zależności od planowanej godziny kursu w ciągu całego dnia (dane do wykresu dobowego).

**Parametry zapytania (Query Params):**
| Parametr | Typ | Wymagany | Opis |
| :--- | :--- | :--- | :--- |
| `line` | `string` | Tak | Oznaczenie linii |
| `direction` | `string` | Tak | Kierunek kursu |
| `stop` | `string` | Tak | Identyfikator przystanku |

*Przykład:* `GET /api/v1/average_delays?line=126&direction=0&stop=7538`

**Odpowiedź (`200 OK`) — szkic oryginalny:**
```json
{
  "delays": [
    { "07:00": 84.5 },
    { "08:00": 215.2 },
    { "09:00": 110.0 }
  ]
}
```

---

### 2.7. `GET /api/v1/current`
Zwraca aktualny stan wybranego kursu: współrzędne GPS pojazdu, przewidywane opóźnienie oraz przewidywany czas przyjazdu na przystanek.

**Parametry zapytania (Query Params):**
| Parametr | Typ | Wymagany | Opis |
| :--- | :--- | :--- | :--- |
| `trip_id` | `string` | Tak | Identyfikator aktywnego kursu |
| `stop` | `string` | Tak | Identyfikator przystanku |

*Przykład:* `GET /api/v1/current?trip_id=20261109_3_130095198_13&stop=7538`

**Odpowiedź (`200 OK`):**
```json
{
  "position": {
    "longitude": 19.8746796,
    "latitude": 50.0635
  },
  "expected_delay": 103,
  "expected_arrival_time": "2026-11-26T16:32:43+01:00"
}
```

---

## 3. Endpointy Wizualizacji (`/api/v1/visualizations`)

### 3.1. `GET /api/v1/visualizations/heatmap_old`
Zwraca historyczną mapę ciepła opóźnień dla wybranej godziny w postaci macierzy 2D.

**Parametry zapytania (Query Params):**
| Parametr | Typ | Wymagany | Opis |
| :--- | :--- | :--- | :--- |
| `hour` | `integer` (`0–23`) | Tak | Godzina doby, dla której generowana jest siatka opóźnień |

*Przykład:* `GET /api/v1/visualizations/heatmap_old?hour=8`

**Odpowiedź (`200 OK`):**
```json
{
  "data": [
    [0.0, 12.5, 45.0],
    [10.0, 120.3, 88.0]
  ]
}
```

---

### 3.2. `GET /api/v1/visualizations/heatmap_now`
Zwraca bieżącą mapę opóźnień w czasie rzeczywistym dla aktualnie kursujących pojazdów jako zbiór trójek `(longitude, latitude, delay)`.

*Przykład:* `GET /api/v1/visualizations/heatmap_now`

**Odpowiedź (`200 OK`):**
```json
{
  "data": [
    [
      [19.8746796, 50.0635, 103],
      [19.9449799, 50.06465, 240]
    ]
  ]
}
```
*(Uwaga: jeśli to płaska lista punktów `[longitude, latitude, delay]`, wystarczy zagnieżdżenie 2-poziomowe `[[lon, lat, delay], ...]`, a 3-poziomowe ma sens, gdy grupujesz punkty np. w komórki siatki lub serie.)*

---

## 4. Planowane Endpointy Operacyjne i AI (zgodnie z `ARCHITECTURE.md`)

Te endpointy nie należą do UI pasażera, ale są kluczowe dla Kubernetes, monitoringu i warstwy Agent/RAG:

| Metoda | Ścieżka | Przeznaczenie |
| :--- | :--- | :--- |
| `GET` | `/health` | Kubernetes `livenessProbe` (czy proces API żyje) |
| `GET` | `/ready` | Kubernetes `readinessProbe` (czy API ma połączenie z PostgreSQL i Qdrant) |
| `GET` | `/metrics` | Metryki w formacie Prometheus (czasy odpowiedzi, liczba błędów, opóźnienie feedu) |
| `POST` | `/api/v1/assistant/chat` | Endpoint dla Agenta LLM (SQL + RAG Qdrant + predykcja ML) |

---

## 5. Uwagi Projektowe i Rzeczy do Przemyślenia Przed Implementacją

1. **Wpływ API na warstwę zbierania danych (ważne na Etap 1!):**
   - `/lines` zwraca `lines_bus` i `lines_tram` → docelowo kolektory muszą pobierać zarówno dane autobusowe (`_A`), jak i tramwajowe (`_T`).
   - `/current` i `/visualizations/heatmap_now` wymagają współrzędnych `longitude` / `latitude` → poza `TripUpdates_A.pb` potrzebujesz też zbierać **`VehiclePositions_A.pb`** (i `_T`), ponieważ `TripUpdates` nie zawiera GPS-u.
   - `trip_id` w GTFS ZTP Kraków zawiera datę kursu w prefiksie (np. `20261109_...`), więc dla `/delays:(trip_id, stop, depth)` (historia z wielu dni wstecz) ten sam kurs w innym dniu może mieć inne `trip_id` — warto przemyśleć grupowanie po `(route_id, direction_id, scheduled_departure_time, stop_id)` zamiast samego `trip_id`.
2. **Kształt obiektów JSON (Pydantic / TypeScript):**
   - Zamiast jednokluczowych słowników w listach (`[{"07:45": "trip_123"}]`, `[{"2026-11-24": 103}]`), dużo łatwiej walidować i typować na backendzie oraz frontendzie stałe klucze obiektów:
     ```json
     { "time": "07:45", "trip_id": "20261109_3_130095198_13" }
     { "date": "2026-11-24", "delay_seconds": 103 }
     ```
   - Warto też zawsze jawnie ustalić jednostkę `delay` (np. sekundy) i format czasu (ISO 8601 z offsetem strefy czasowej).
3. **Metadane dla `heatmap_old` (macierz 2D):**
   - Sama macierz 2D bez informacji o granicach geograficznych (`bbox: [min_lon, min_lat, max_lon, max_lat]` i rozdzielczości siatki `step`) nie powie mapie na frontendzie, gdzie położyć poszczególne komórki — warto rozważyć dodanie metadanych siatki obok `"data"`.
4. **Spójność URL i kodów błędów:**
   - Ujednolicić domenę (`jaksiespoznie.pl`).
   - Ustalić standard odpowiedzi błędów (np. `404 Not Found` gdy kurs nie jest aktualnie aktywny w `/current`, `422 Unprocessable Entity` dla niepoprawnych parametrów — FastAPI robi to automatycznie).
