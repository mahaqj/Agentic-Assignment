# Assignment 3 Phase 1: The Writer's Room - Project Summary

## Overview
This project implements **Phase 1 of PROJECT MONTAGE**, titled "The Writer's Room". It is an autonomous multi-agent pipeline designed to transform human intent into structured screenplays and character visuals using an agentic workflow.

## What Was Done and How

### 1. Multi-Agent Orchestration (LangGraph)
- **Framework**: Developed using `LangGraph` to ensure a stateful, predictable, and reversible workflow.
- **State Management**: A centralized `AgenticState` (defined in `state.py`) tracks the mode (Auto/Manual), the evolving script manifest, validation status, character profiles, and image paths.
- **Workflow Graph**: Orchestrated in `main_graph.py`, implementing routing logic between the Scriptwriter, Validator, HITL, Character Designer, and Image Synthesis nodes.

### 2. Autonomous Agents
- **Scriptwriter Agent**: Uses a Groq-powered Llama 3.3 model with LangChain's `with_structured_output` to generate production-ready screenplay segments. It autonomously interprets prompts and decomposes them into scenes, dialogues, and visual cues.
- **Script Validator Agent**: Implemented logic to verify script integrity (headings, actions, dialogue labels) for both manual and autonomous modes.
- **Character Designer Agent**: Performs structured extraction of character traits and physical descriptions from the script using Pydantic enforcers.
- **Image Synthesizer Agent**: Generates consistent character visuals by mapping character descriptions to an image generation tool.

### 3. MCP-Based Tool Discovery
- **Strict Compliance**: Followed the rubric's "No Hardcoding" constraint. All tools (script generation, memory commit, image synth, footage query) are registered in an **MCP-like Tool Registry** in `tools.py`.
- **Dynamic Invocation**: Agents discover and invoke tools at runtime via the `discover_tools()` registry interface.

### 4. Stateful Memory System
- **Vector Database**: Integrated **ChromaDB** in `memory.py` to store script history and character metadata.
- **Continuity**: The `MemoryManager` handles upserting scenes and character profiles, allowing the system to maintain identity and narrative consistency.

### 5. Deliverables Generated
- `scene_manifest.json`: A structured JSON representation of the entire screenplay.
- `character_db.json`: A persistent store for character identities.
- `images/`: A directory containing AI-generated character reference visuals.

## Testing
<!-- USER: ADD YOUR MANUAL TESTING STEPS AND RESULTS BELOW -->
- **System Launch**: Verified the entry point `app.py` correctly toggles between "Auto" and "Manual" modes.
- **Auto Mode Test**: Provided a prompt "A standoff in a rainy neo-tokyo" and verified multi-scene generation.
- **Manual Mode Test**: Validated `manual_script.json` structure parsing.
- **HITL Verification**: Confirmed the pipeline pauses for human feedback and obeys "yes/no" directives.
- **Vector DB Verification**: Checked `chroma_db` folder for persistence of stored records.
