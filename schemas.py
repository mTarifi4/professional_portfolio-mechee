from typing import List, Literal, Optional

from pydantic import BaseModel, Field

ValidImage = Literal["battery_diagram.svg", "fuse_diagram.svg", None]


class DiagnosticStep(BaseModel):
    order: int = Field(description="The sequential step number")
    action: str = Field(description="Action title (e.g., 'Check Voltage')")
    detail: str = Field(description="Precise technical instruction")
    image_ref: Optional[ValidImage] = Field(
        description="Select 'battery_diagram.svg' for HV/Battery issues, 'fuse_diagram.svg' for wiring, else null",
        default=None
    )


class DiagnosisResponse(BaseModel):
    title: str = Field(description="A professional title for the diagnosis")
    steps: List[DiagnosticStep]


# These IDs must match the keys in services/cases/tesla_y_cases.py
CaseID = Literal[
    "gearbox_fluid_rear_drive_unit_3du_drain_and_refill",
    "12v_lv_power_disconnect_and_connect",
    "sensor_tpms_remove_and_replace",
    "none"
]

class RouterDecision(BaseModel):
    case_id: CaseID = Field(
        description="The ID of the known case if the symptom matches perfectly, or 'none' if it's a new/unknown issue."
    )