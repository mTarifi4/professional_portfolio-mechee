import requests


def lookup_vin_from_api(vin):
    """
    Queries the NHTSA API to decode a VIN.
    Returns a dictionary of vehicle attributes or None if failed.
    """
    base_url = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues"
    
    try:
        response = requests.get(f"{base_url}/{vin}", params={'format': 'json'}, timeout=10)
        response.raise_for_status()
        
        data = response.json()

        if data.get('Results'):
            vehicle_data = data['Results'][0]
            
            make = vehicle_data.get('Make')
            if not make:
                return None
            
            return {
                'vin': vin,
                'year': vehicle_data.get('ModelYear'),
                'make': make,
                'model': vehicle_data.get('Model'),
                'manufacturer': vehicle_data.get('Manufacturer'),
                'vehicle_type': vehicle_data.get('VehicleType'),
            }
        return None

    except requests.exceptions.RequestException as e:
        print(f"NHTSA API request failed: {e}")
        return None


def lookup_vin(vin, db, VinCache):
    """
    Look up VIN with caching. Checks database cache first, 
    then calls NHTSA API if not found.
    Returns vehicle data dict or None.
    """
    if len(vin) != 17:
        return None
    
    vin = vin.upper()
    
    cached = VinCache.query.get(vin)
    if cached:
        print(f"VIN cache hit: {vin}")
        return cached.to_dict()
    
    print(f"VIN cache miss, calling NHTSA API: {vin}")
    vehicle_data = lookup_vin_from_api(vin)
    
    if vehicle_data and vehicle_data.get('make'):
        cache_entry = VinCache(
            vin=vin,
            year=vehicle_data.get('year'),
            make=vehicle_data.get('make'),
            model=vehicle_data.get('model'),
            manufacturer=vehicle_data.get('manufacturer'),
            vehicle_type=vehicle_data.get('vehicle_type')
        )
        db.session.add(cache_entry)
        try:
            db.session.commit()
            print(f"VIN cached: {vin}")
        except Exception as e:
            db.session.rollback()
            print(f"Failed to cache VIN: {e}")
        
        return vehicle_data
    
    return None


def get_diagnosis(vin, symptom, db=None, VinCache=None, provided_vehicle_info=None):
    """
    Generate a diagnostic checklist based on VIN and symptom.
    Uses VIN lookup to provide vehicle-specific diagnostics with graceful fallback.
    Can also accept pre-provided vehicle info (from saved vehicles or manual entry).
    """
    vehicle_info = provided_vehicle_info
    vehicle_description = "Electric Vehicle"
    
    if not vehicle_info and db and VinCache and vin:
        vehicle_info = lookup_vin(vin, db, VinCache)
    
    if vehicle_info and vehicle_info.get('make'):
        vehicle_description = f"{vehicle_info.get('year', '')} {vehicle_info.get('make', '')} {vehicle_info.get('model', '')}".strip()
    
    symptom_lower = symptom.lower() if symptom else ""
    
    if "battery" in symptom_lower or "charge" in symptom_lower or "range" in symptom_lower:
        title = f"Battery/Charging Issue - {vehicle_description}"
        steps = [
            {
                "order": 1,
                "action": "Check 12V Auxiliary Battery",
                "detail": "Test voltage and connections. Low 12V can prevent HV system activation.",
                "image_ref": "battery_diagram.svg"
            },
            {
                "order": 2,
                "action": "Inspect Charging Port",
                "detail": "Look for debris, damage, or corrosion on charging connector.",
                "image_ref": None
            },
            {
                "order": 3,
                "action": "Check Battery Management System (BMS) Codes",
                "detail": "Use diagnostic scanner to read HV battery module status.",
                "image_ref": None
            },
            {
                "order": 4,
                "action": "Verify Charging Cable and EVSE",
                "detail": "Test with alternate charging equipment if available.",
                "image_ref": None
            }
        ]
    elif "motor" in symptom_lower or "power" in symptom_lower or "acceleration" in symptom_lower:
        title = f"Motor/Power Issue - {vehicle_description}"
        steps = [
            {
                "order": 1,
                "action": "Check Inverter Fault Codes",
                "detail": "Scan for motor controller diagnostic trouble codes.",
                "image_ref": None
            },
            {
                "order": 2,
                "action": "Inspect High Voltage Connections",
                "detail": "With HV system disabled, check motor phase connections.",
                "image_ref": "fuse_diagram.svg"
            },
            {
                "order": 3,
                "action": "Test Motor Temperature Sensors",
                "detail": "Verify temperature readings are within normal range.",
                "image_ref": None
            },
            {
                "order": 4,
                "action": "Check Coolant Level and Flow",
                "detail": "Electric motors require proper thermal management.",
                "image_ref": None
            }
        ]
    elif "brake" in symptom_lower or "regen" in symptom_lower:
        title = f"Regenerative Braking Issue - {vehicle_description}"
        steps = [
            {
                "order": 1,
                "action": "Check Brake System Codes",
                "detail": "Scan ABS/stability control module for faults.",
                "image_ref": None
            },
            {
                "order": 2,
                "action": "Verify Battery State of Charge",
                "detail": "Regen braking may be limited when battery is near full.",
                "image_ref": "battery_diagram.svg"
            },
            {
                "order": 3,
                "action": "Inspect Brake Pedal Position Sensor",
                "detail": "Faulty sensor can affect regen calibration.",
                "image_ref": None
            },
            {
                "order": 4,
                "action": "Check for Software Updates",
                "detail": "Regen behavior may be adjustable via OTA update.",
                "image_ref": None
            }
        ]
    else:
        title = f"HV Isolation Fault Detected - {vehicle_description}"
        steps = [
            {
                "order": 1,
                "action": "Disconnect 12V Battery",
                "detail": "Remove negative terminal to disable low-voltage systems.",
                "image_ref": "battery_diagram.svg"
            },
            {
                "order": 2,
                "action": "Check Pyro Fuse",
                "detail": "Inspect high-voltage fuse for continuity.",
                "image_ref": "fuse_diagram.svg"
            },
            {
                "order": 3,
                "action": "Measure HV Isolation Resistance",
                "detail": "Use insulation tester to check for ground faults.",
                "image_ref": None
            },
            {
                "order": 4,
                "action": "Inspect HV Wiring Harness",
                "detail": "Look for chafing, moisture ingress, or damaged insulation.",
                "image_ref": None
            }
        ]
    
    return {
        "title": title,
        "vehicle_info": vehicle_info,
        "steps": steps
    }
