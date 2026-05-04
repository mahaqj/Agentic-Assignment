from langgraph.graph import StateGraph, START, END
from langgraph.constants import Send
from typing import Dict, Any
from phase2_state import Phase2State
from phase2_agents import (
    scene_parser_node, voice_synth_node, video_gen_node, 
    face_swap_node, lip_sync_node, memory_finish_node
)

def continue_to_scenes(state: Phase2State):
    """Router: Fans out to per-scene processing."""
    tasks = state.get("scene_tasks", [])
    return [Send("per_scene_graph", {**state, "current_task": t}) for t in tasks]

# Build the Per-Scene Subgraph
scene_builder = StateGraph(Phase2State)

scene_builder.add_node("voice_synth", voice_synth_node)
scene_builder.add_node("video_gen", video_gen_node)
scene_builder.add_node("face_swap", face_swap_node)
scene_builder.add_node("lip_sync", lip_sync_node)
scene_builder.add_node("memory_commit", memory_finish_node)

# FIX 1: Intra-Scene Parallelism Flow
scene_builder.add_edge(START, "voice_synth")
scene_builder.add_edge(START, "video_gen")
scene_builder.add_edge("video_gen", "face_swap")

# Convergence: Wait for both branches
scene_builder.add_edge(["voice_synth", "face_swap"], "lip_sync")
scene_builder.add_edge("lip_sync", "memory_commit")
scene_builder.add_edge("memory_commit", END)

per_scene_graph = scene_builder.compile()

# Build the Main Phase 2 Graph
builder = StateGraph(Phase2State)

builder.add_node("parser", scene_parser_node)
builder.add_node("per_scene_graph", per_scene_graph)

builder.add_edge(START, "parser")
builder.add_conditional_edges("parser", continue_to_scenes, ["per_scene_graph"])
builder.add_edge("per_scene_graph", END)

phase2_workflow = builder.compile()
