from typing import TypedDict, List, Dict, Annotated
import operator

def reduce_last(old, new):
    return new

class Phase2State(TypedDict):
    scene_tasks: Annotated[List[Dict], reduce_last]
    current_scene_id: Annotated[str, reduce_last]
    current_task: Annotated[Dict, reduce_last]
    # Use operator.ior to safely merge dict updates from parallel branches
    audio_paths: Annotated[Dict[str, str], operator.ior]
    frame_dirs: Annotated[Dict[str, str], operator.ior]
    mapped_frame_dirs: Annotated[Dict[str, str], operator.ior]
    final_video_paths: Annotated[Dict[str, str], operator.ior]
    processing_status: Annotated[Dict[str, str], operator.ior]
