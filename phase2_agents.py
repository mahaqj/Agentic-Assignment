import json
import os
import cv2
import numpy as np
from typing import Dict, Any
from phase2_state import Phase2State
from tools import discover_tools, __MCP_TOOL_REGISTRY__
from memory import memory_db

def scene_parser_node(state: Phase2State) -> dict:
    """Reads scene_manifest.json and decomposes into task units."""
    print("--- ACT: Scene Parser ---")
    
    if not os.path.exists("scene_manifest.json"):
        return {"processing_status": {"global": "failed: manifest not found"}}
        
    with open("scene_manifest.json", "r") as f:
        manifest_str = f.read()
        
    get_tasks = __MCP_TOOL_REGISTRY__["get_task_graph"]
    tasks_json = get_tasks.invoke({"scene_manifest": manifest_str})
    tasks = json.loads(tasks_json)
    
    if "error" in tasks:
        return {"processing_status": {"global": f"failed: {tasks['error']}"}}
        
    return {"scene_tasks": tasks}

def voice_synth_node(state: Phase2State) -> dict:
    """Generates speech for a character's dialogue line."""
    task = state.get("current_task", {})
    scene_id = task.get("scene_id")
    char = task.get("character")
    text = task.get("dialogue")
    out_path = task.get("audio_path")
    
    print(f"--- ACT: Voice Synth [{scene_id} - {char}] ---")
    
    # Resumability check
    if os.path.exists(out_path):
        print(f"Skipping voice synth: {out_path} already exists.")
        return {"audio_paths": {scene_id: out_path}}
        
    try:
        synth_tool = __MCP_TOOL_REGISTRY__["voice_cloning_synthesizer"]
        result_path = synth_tool.invoke({
            "text": text,
            "character_name": char,
            "emotion": "neutral",
            "output_path": out_path
        })
        return {"audio_paths": {scene_id: result_path}}
    except Exception as e:
        print(f"Error in voice synth: {e}")
        return {"processing_status": {scene_id: f"failed: {str(e)}"}}

def video_gen_node(state: Phase2State) -> dict:
    """Generates visually meaningful video frames per scene."""
    task = state.get("current_task", {})
    scene_id = task.get("scene_id")
    char = task.get("character")
    cues = task.get("visual_cues")
    frames_dir = task.get("video_path")
    original_scene_id = task.get("original_scene_id", "1")
    
    print(f"--- ACT: Video Gen [{scene_id}] ---")
    
    # Resumability check
    first_frame = os.path.join(frames_dir, "frame_000.png")
    if os.path.exists(first_frame):
        print(f"Skipping video gen: {frames_dir} already exists.")
        return {"frame_dirs": {scene_id: frames_dir}}
        
    try:
        os.makedirs(frames_dir, exist_ok=True)
        os.makedirs("stock_footage", exist_ok=True)
        
        # --- TIER 1: STOCK FOOTAGE MATCHING (Option B) ---
        clean_id = original_scene_id.replace(" ", "_")
        target_video = None
        
        # 1. Exact match by Name/ID
        potential_exact = [f"stock_footage/{clean_id}.mp4", f"stock_footage/{scene_id}.mp4"]
        for p in potential_exact:
            if os.path.exists(p):
                target_video = p
                print(f"Using exact stock footage match: {p}")
                break
        
        # 2. Keyword match (if no exact match)
        if not target_video:
            available_clips = os.listdir("stock_footage")
            keywords = [w.lower() for w in cues.split() if len(w) > 4]
            for clip in available_clips:
                if any(k in clip.lower() for k in keywords):
                    target_video = os.path.join("stock_footage", clip)
                    print(f"Using keyword stock footage match: {clip}")
                    break
        
        # --- TIER 2: AI ENVIRONMENT SYNTHESIS (Option A) ---
        if not target_video:
            print("No stock footage found. Using AI image sequence generation fallback...")
            gen_tool = __MCP_TOOL_REGISTRY__["generate_environment_image"]
            bg_path = gen_tool.invoke({"prompt": cues, "scene_id": scene_id})
            
            if os.path.exists(bg_path) and os.path.getsize(bg_path) > 1000:
                base_frame = cv2.imread(bg_path)
                base_frame = cv2.resize(base_frame, (1280, 720))
            else:
                # --- TIER 3: REFINED FALLBACK (Title Card Style) ---
                print("AI generation failed or timed out. Using production slate fallback.")
                base_frame = np.zeros((720, 1280, 3), dtype=np.uint8)
                # Gradient background (blue to black)
                for y in range(720):
                    color = int(40 * (1 - y/720))
                    base_frame[y, :] = (color + 20, 10, 5) # BGR
                
                cv2.putText(base_frame, f"SCENE: {scene_id}", (50, 100), 
                            cv2.FONT_HERSHEY_DUPLEX, 1.5, (255, 255, 255), 2)
                cv2.putText(base_frame, cues[:100] + "...", (50, 400), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 1)

            # Composite Character Overlay
            char_img_path = f"images/{char.lower().replace(' ', '_')}.png"
            if os.path.exists(char_img_path):
                char_img = cv2.imread(char_img_path)
                if char_img is not None:
                    ch, cw = 300, 300
                    char_resized = cv2.resize(char_img, (cw, ch))
                    # Safely place in bottom right
                    y_offset = 720 - ch - 50
                    x_offset = 1280 - cw - 50
                    base_frame[y_offset:y_offset+ch, x_offset:x_offset+cw] = char_resized
                    cv2.rectangle(base_frame, (x_offset, y_offset), (x_offset+cw, y_offset+ch), (255,255,255), 3)

            # Generate frame sequence (minimum 24 frames)
            for i in range(24):
                frame_path = os.path.join(frames_dir, f"frame_{i:03d}.png")
                cv2.imwrite(frame_path, base_frame)
            
            return {"frame_dirs": {scene_id: frames_dir}}

        # --- PROCESS INGESTED VIDEO ---
        cap = cv2.VideoCapture(target_video)
        count = 0
        while True:
            ret, frame = cap.read()
            if not ret or count >= 120: # Cap at 5 seconds for safety
                break
            frame = cv2.resize(frame, (1280, 720))
            cv2.imwrite(os.path.join(frames_dir, f"frame_{count:03d}.png"), frame)
            count += 1
        cap.release()
        return {"frame_dirs": {scene_id: frames_dir}}

    except Exception as e:
        print(f"Error in video gen: {e}")
        return {"processing_status": {scene_id: f"failed: {str(e)}"}}

def face_swap_node(state: Phase2State) -> dict:
    """Maps character face onto video frames."""
    task = state.get("current_task", {})
    scene_id = task.get("scene_id")
    char = task.get("character")
    frames_dir = state["frame_dirs"].get(scene_id)
    
    print(f"--- ACT: Face Swap [{scene_id}] ---")
    
    if not frames_dir:
        return {}

    mapped_dir = os.path.join(frames_dir, "mapped")
    # Resumability check
    if os.path.exists(mapped_dir) and len(os.listdir(mapped_dir)) >= 24:
        print(f"Skipping face swap: {mapped_dir} already exists.")
        return {"mapped_frame_dirs": {scene_id: mapped_dir}}

    try:
        # Validate character in DB first
        validator = __MCP_TOOL_REGISTRY__["identity_validator"]
        v_res = validator.invoke({"character_name": char})
        if "valid" not in v_res:
            print(f"Identity validation failed for {char}: {v_res}")
            return {"processing_status": {scene_id: f"failed identity: {v_res}"}}

        swapper = __MCP_TOOL_REGISTRY__["face_swapper"]
        char_img_path = f"images/{char.lower().replace(' ', '_')}.png"
        
        os.makedirs(mapped_dir, exist_ok=True)
        
        for frame_file in os.listdir(frames_dir):
            if frame_file.endswith(".png"):
                full_path = os.path.join(frames_dir, frame_file)
                swapper.invoke({
                    "frame_path": full_path,
                    "character_image_path": char_img_path,
                    "character_name": char
                })
        
        return {"mapped_frame_dirs": {scene_id: mapped_dir}}
    except Exception as e:
        print(f"Error in face swap: {e}")
        return {"processing_status": {scene_id: f"failed: {str(e)}"}}

def lip_sync_node(state: Phase2State) -> dict:
    """Fuses audio and video into final scene clip."""
    task = state.get("current_task", {})
    scene_id = task.get("scene_id")
    audio_path = state["audio_paths"].get(scene_id)
    mapped_dir = state["mapped_frame_dirs"].get(scene_id)
    
    print(f"--- ACT: Lip Sync (Fusion) [{scene_id}] ---")
    
    if not audio_path or not mapped_dir:
        print(f"Missing inputs for lip sync: audio={audio_path}, frames={mapped_dir}")
        return {"processing_status": {scene_id: "failed: missing inputs"}}
        
    out_video = f"raw_scenes/{scene_id}.mp4"
    # Resumability
    if os.path.exists(out_video):
        print(f"Skipping lip sync: {out_video} already exists.")
        return {"final_video_paths": {scene_id: out_video}, "processing_status": {scene_id: "done"}}

    try:
        aligner = __MCP_TOOL_REGISTRY__["lip_sync_aligner"]
        final_path = aligner.invoke({
            "audio_path": audio_path,
            "frames_dir": mapped_dir,
            "output_path": out_video,
            "scene_id": scene_id
        })
        return {"final_video_paths": {scene_id: final_path}, "processing_status": {scene_id: "done"}}
    except Exception as e:
        print(f"Error in lip sync: {e}")
        return {"processing_status": {scene_id: f"failed: {str(e)}"}}

def memory_finish_node(state: Phase2State) -> dict:
    """Commits final status of a scene to memory."""
    task = state.get("current_task", {})
    scene_id = task.get("scene_id")
    status = state["processing_status"].get(scene_id, "unknown")
    
    print(f"--- ACT: Memory Commit [{scene_id}: {status}] ---")
    
    memory_db.commit_script_segment(
        scene_id=scene_id,
        content=f"Phase 2 status: {status}",
        metadata={"status": status, "phase": "2"}
    )
    return {}
