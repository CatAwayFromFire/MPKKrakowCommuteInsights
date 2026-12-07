import psycopg


class ApiFetcher():
    def __init__(self, dbAddress):
        self.dbAddress = dbAddress

    def lines(self):
        with psycopg.connect(self.dbAddress)as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT route_id from routes WHERE valid_to is NULL")
                response = cur.fetchall()
            return [row[0] for row in response]
    def directions(self, line : str):
        with psycopg.connect(self.dbAddress)as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT DISTINCT trip_headsign, direction_id FROM trips WHERE route_id = %s AND valid_to is null;",(line,))
                response = cur.fetchall()
            return [(row[0],row[1]) for row in response]

    def stops(self,line: str, trip_headsign: str):
        #TODO poprawic tak aby zwracalo przystanik sortujac po kolejnosci a nie alfabetycznie
        with psycopg.connect(self.dbAddress)as conn:
            with conn.cursor() as cur:
                cur.execute("""SELECT DISTINCT stop_name
FROM trips t
JOIN stop_times st ON t.trip_id = st.trip_id
JOIN stops s ON s.stop_id = st.stop_id
WHERE t.route_id = %s AND t.trip_headsign = %s;""",(line, trip_headsign))
                response = cur.fetchall()
            return [(row[0]) for row in response]
    def trips(self,line: str, trip_headsign: str, stop_name: str):
        with psycopg.connect(self.dbAddress)as conn:
            with conn.cursor() as conn:
                conn.execute("""SELECT DISTINCT departure_time
FROM stop_times st
JOIN trips t ON t.trip_id = st.trip_id
JOIN stops s ON st.stop_id = s.stop_id
WHERE t.route_id = %s and t.trip_headsign = %s and s.stop_name = %s;""",(line, trip_headsign, stop_name))
                response = conn.fetchall()
            return [(row[0]) for row in response]
