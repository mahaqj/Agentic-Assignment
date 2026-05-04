from typing import TypedDict, List, Optional, Dict, Any
import operator
from pydantic import BaseModel, Field

class Scene(BaseModel):
    scene_id: str
    heading: str
    action: str
    dialogue: List[Dict[str, str]]
    visual_cues: str

class AgenticState(TypedDict):
    # Inputs
    mode: str  # "manual" or "auto"
    prompt: Optional[str]
    raw_script: Optional[str]
    
    # Internal State
    scene_manifest: List[Scene]
    validation_passed: bool
    validation_feedback: Optional[str]
    character_profiles: Dict[str, Any]
    image_paths: Dict[str, str]
    
    # Output signals
    hitl_approved: bool
    final_output_path: str
