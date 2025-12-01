from typing import List, Optional, Literal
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
