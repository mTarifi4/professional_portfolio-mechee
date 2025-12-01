import logging
import requests

logger = logging.getLogger(__name__)


class VehicleService:
    def __init__(self, db, vin_cache_model):
        self.db = db
        self.VinCache = vin_cache_model

    def _fetch_nhtsa(self, vin: str):
        """Private method: strictly handles the external API call"""
        base_url = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues"
        try:
            response = requests.get(f"{base_url}/{vin}", params={'format': 'json'}, timeout=10)
            response.raise_for_status()
            results = response.json().get('Results', [])
            if not results:
                return None
            
            data = results[0]
            if not data.get('Make'):
                return None

            return {
                'vin': vin,
                'year': data.get('ModelYear'),
                'make': data.get('Make'),
                'model': data.get('Model'),
                'manufacturer': data.get('Manufacturer'),
                'vehicle_type': data.get('VehicleType'),
            }
        except Exception as e:
            logger.warning(f"NHTSA API failed: {e}")
            return None

    def lookup_vin(self, vin: str):
        """Orchestrator: Checks DB cache first, then API"""
        if not vin or len(vin) != 17:
            return None
        vin = vin.upper()

        cached = self.VinCache.query.get(vin)
        if cached:
            logger.info(f"VIN cache hit: {vin}")
            return cached.to_dict()

        logger.info(f"VIN cache miss, calling NHTSA API: {vin}")
        data = self._fetch_nhtsa(vin)
        if data:
            try:
                new_entry = self.VinCache(
                    vin=data['vin'],
                    year=data.get('year'),
                    make=data.get('make'),
                    model=data.get('model'),
                    manufacturer=data.get('manufacturer'),
                    vehicle_type=data.get('vehicle_type')
                )
                self.db.session.add(new_entry)
                self.db.session.commit()
                logger.info(f"VIN cached: {vin}")
            except Exception as e:
                self.db.session.rollback()
                logger.error(f"Failed to cache VIN: {e}")
        
        return data
