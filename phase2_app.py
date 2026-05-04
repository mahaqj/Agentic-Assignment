import os
import json
from phase2_graph import phase2_workflow

def run_phase_2():
    print("================================================================")
    print("PROJECT MONTAGE - Phase 2: The Studio Floor")
    print("================================================================\n")
    
    # 1. Initialize State
    initial_state = {
        "scene_tasks": [],
        "current_scene_id": "",
        "current_task": {},
        "audio_paths": {},
        "frame_dirs": {},
        "mapped_frame_dirs": {},
        "final_video_paths": {},
        "processing_status": {}
    }
    
    # Create required directories
    os.makedirs("audio_tracks", exist_ok=True)
    os.makedirs("raw_frames", exist_ok=True)
    os.makedirs("raw_scenes", exist_ok=True)
    
    # 2. Execute Workflow
    print("Launching LangGraph Workflow...")
    final_state = phase2_workflow.invoke(initial_state)
    
    # 3. Print Final Summary
    print("\n" + "="*50)
    print("PHASE 2 PROCESSING SUMMARY")
    print("="*50)
    
    status = final_state.get("processing_status", {})
    video_paths = final_state.get("final_video_paths", {})
    
    succeeded = 0
    failed = 0
    
    for scene_id, stat in status.items():
        if stat == "done":
            path = video_paths.get(scene_id, "Unknown path")
            print(f"[SUCCESS] {scene_id}: Saved to {path}")
            succeeded += 1
        else:
            print(f"[FAILURE] {scene_id}: {stat}")
            failed += 1
            
    print("\n" + "="*50)
    print(f"Total Scenes: {len(status)}")
    print(f"Succeeded:   {succeeded}")
    print(f"Failed:      {failed}")
    print("="*50)

if __name__ == "__main__":
    run_phase_2()
