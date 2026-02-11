import os
import geoip2.database

class GeoLocator:
    def __init__(self, db_path="GeoLite2-City.mmdb"):
        self.reader = None
        if os.path.isfile(db_path):
            try:
                self.reader = geoip2.database.Reader(db_path)
            except Exception:
                pass

    def get_location(self, ip):
        if self.reader is None:
            return {"country": None, "city": None, "lat": None, "lon": None}
        try:
            response = self.reader.city(ip)
            return {
                "country": response.country.name,
                "city": response.city.name,
                "lat": response.location.latitude,
                "lon": response.location.longitude
            }
        except Exception:
            return {"country": None, "city": None, "lat": None, "lon": None}
