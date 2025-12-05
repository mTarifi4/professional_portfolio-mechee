# services/static_cases.py

TESLA_MODEL_Y_CASES = {
    "black_screen_restart": {
        "title": "Display Screen Black / Unresponsive (Tesla Model Y)",
        "steps": [
            {
                "order": 1,
                "action": "Perform Scroll Wheel Reset",
                "detail": "Press and hold both scroll wheels on the steering wheel until the touchscreen turns black. Wait for the Tesla 'T' logo to appear.",
                "image_ref": None
            },
            {
                "order": 2,
                "action": "Check for Sounds",
                "detail": "While the screen is black, listen for turn signal clicks or audio. If sounds persist, the computer is alive, and it is likely just a display crash.",
                "image_ref": None
            },
            {
                "order": 3,
                "action": "Power Cycle Vehicle",
                "detail": "If scroll wheel reset fails: Controls > Safety > Power Off. Wait 2 minutes without touching brake/door. Press brake to restart.",
                "image_ref": "battery_diagram.svg"
            }
        ]
    },
    "charge_port_latch": {
        "title": "Charge Port Latch Stuck / Not Unlocking",
        "steps": [
            {
                "order": 1,
                "action": "Use Manual Release Cable",
                "detail": "Open the trunk. Locate the emergency release cable (usually a loop) on the side of the charge port trim. Pull gently.",
                "image_ref": "fuse_diagram.svg"
            },
            {
                "order": 2,
                "action": "Clean Latch Mechanism",
                "detail": "Check for debris, ice, or corrosion blocking the locking pin inside the port.",
                "image_ref": None
            },
            {
                "order": 3,
                "action": "Check Low Voltage Battery",
                "detail": "A failing 12V/16V Li-Ion auxiliary battery can prevent the latch actuator from firing.",
                "image_ref": "battery_diagram.svg"
            }
        ]
    },
    # Add your other 3 cases here...
}

def get_static_case(case_id):
    return TESLA_MODEL_Y_CASES.get(case_id)