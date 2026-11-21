import logging
import requests

logger = logging.getLogger(__name__)


class VehicleService:
    """
    Handles all vehicle-related operations:
    - VIN decoding via NHTSA API with caching
    - Saved vehicle retrieval from database
    """
    
    def __init__(self, db, vin_cache_model, vehicle_model=None):
        """
        Initialize with database and model dependencies.
        
        Args:
            db: SQLAlchemy database instance
            vin_cache_model: VinCache model class for VIN caching
            vehicle_model: Vehicle model class for saved vehicles (optional)
        """
        self.db = db
        self.VinCache = vin_cache_model
        self.Vehicle = vehicle_model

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
        """
        Look up vehicle info by VIN. Checks cache first, then NHTSA API.
        
        Args:
            vin: 17-character Vehicle Identification Number
            
        Returns:
            Dict with vehicle info or None if invalid/not found
        """
        if not vin or len(vin) != 17:
            return None
        vin = vin.upper()

        cached = self.db.session.get(self.VinCache, vin)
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

    def get_saved_vehicle(self, vehicle_id: str, user_id: str):
        """
        Retrieve a saved vehicle by its ID, scoped to a specific user.
        
        Args:
            vehicle_id: UUID of the saved vehicle
            user_id: UUID of the user (for ownership verification)
            
        Returns:
            Dict with vehicle info or None if not found/unauthorized
        """
        if not self.Vehicle:
            logger.warning("Vehicle model not configured for get_saved_vehicle")
            return None
            
        if not vehicle_id or not user_id:
            return None
            
        try:
            vehicle = self.Vehicle.query.filter_by(id=vehicle_id, user_id=user_id).first()
            if vehicle:
                return {
                    'vin': vehicle.vin,
                    'year': vehicle.year,
                    'make': vehicle.make,
                    'model': vehicle.model,
                }
            logger.warning(f"Vehicle {vehicle_id} not found or unauthorized for user {user_id}")
            return None
        except Exception as e:
            logger.error(f"Failed to get saved vehicle {vehicle_id}: {e}")
            return None
