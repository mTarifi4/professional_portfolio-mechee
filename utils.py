def get_diagnosis(vin, symptom):
    """
    Mock AI diagnosis function.
    Returns a diagnostic checklist based on VIN and symptom.
    In production, this would call an actual AI service.
    """
    return {
        "title": "HV Isolation Fault Detected",
        "steps": [
            {
                "order": 1,
                "action": "Disconnect 12V Battery",
                "detail": "Remove negative terminal.",
                "image_ref": "battery_diagram.svg"
            },
            {
                "order": 2,
                "action": "Check Pyro Fuse",
                "detail": "Inspect for continuity.",
                "image_ref": "fuse_diagram.svg"
            }
        ]
    }
