# Chatbot With Memory

A simple Python agent with long-term memory using `mem0`, configured to use a local `Qdrant` instance running in Docker as its vector store.

## Overview

This project is a small memory-enabled agent built around a simple single-file app for the MVP:

- `main.py`: holds the FastAPI app, config, schemas, prompts, and core agent flow
- `mem0`: the memory layer your app talks to for storing and retrieving long-term memory
- `Qdrant`: the vector store backend used by `mem0` for semantic memory search
- `Chat history`: keeps recent conversation turns for short-term context
- `Docker`: runs the local `Qdrant` service during development

The goal is to keep the first version simple, inspectable, and easy to extend.

## High-Level Architecture

```text
Client
  ↓
FastAPI App
  ↓
Chat Service
  ├─→ Load recent chat history
  ├─→ Retrieve relevant memories via mem0
  ├─→ Build prompt
  ├─→ Call LLM
  └─→ Save durable memory via mem0
           ↓
         Qdrant
      (running in Docker)
```

## Core Components

### 1. API Layer

The API layer accepts user messages and returns assistant responses. In this simplified version, the API routes live directly in `app/main.py`.

### 2. Main App Logic

`app/main.py` is the main orchestrator. It manages one chat turn from start to finish:

- receives the latest user message
- loads recent chat history
- retrieves relevant memory
- builds the final prompt
- calls the LLM
- returns the answer
- triggers memory write-back after the response

### 3. Memory Layer

The app uses `mem0` for:

- retrieving relevant long-term memories
- writing new durable memories
- keeping memory separate from raw chat transcripts
- abstracting direct vector-store details away from the rest of the app

### 4. Qdrant

`Qdrant` runs locally in Docker and stores vectorized memories. It acts as the semantic search backend behind `mem0`, rather than being the primary interface your app calls directly.

### 5. Prompt And Model Logic

For the MVP, prompt strings and model-calling code can live in `app/main.py`. You can split them out later if the file gets too large.

## System Flow

Each user request follows this sequence:

1. User sends a message to the API.
2. The app loads recent conversation history.
3. The memory service asks `mem0` for relevant memories.
4. `mem0` queries `Qdrant` for semantically relevant memory matches.
5. The chat service assembles the final prompt using:
   - system instructions
   - recent chat history
   - relevant memories
   - the latest user message
6. The LLM generates a response.
7. The response is returned to the user.
8. After the turn, `mem0` evaluates whether any durable information should be stored.
9. New memory is written through `mem0`, which stores it in `Qdrant` with useful metadata.

## Storage Path

For long-term memory, the storage flow is:

```text
App -> mem0 -> Qdrant (in Docker)
```

This means:

- your application code should mainly call `mem0`
- `mem0` handles memory logic and vector-store interaction
- `Qdrant` is the underlying storage and retrieval engine
- Docker is just how `Qdrant` is run locally

## Short-Term vs Long-Term Context

This project treats context in two different ways:

### Short-Term Context

Recent chat messages used to answer the current turn.

### Long-Term Memory

Stable information that may matter across future conversations, such as:

- user preferences
- recurring projects
- long-term goals
- personal working style
- durable constraints

This separation helps prevent memory pollution and keeps retrieval focused.

## Design Principles

- Keep the MVP small and debuggable
- Do not store every message as memory
- Keep raw chat history separate from vector memory
- Prefer explicit memory retrieval over hidden state
- Make every part easy to swap later

## Suggested MVP Scope

A good first version should support:

- one user
- one `/chat` endpoint
- `mem0` for memory retrieval and writes
- local `Qdrant` via Docker as the vector store backend
- short-term chat history
- prompt-based response generation

## Planned File Structure

```text
app/
  main.py

tests/
docker-compose.yml
requirements.txt
prompts.md
README.md
```

## Next Steps

- run `Qdrant` locally in Docker
- configure `mem0` to use the local vector store
- implement a minimal `/chat` route in `app/main.py`
- add recent chat history handling
- test memory retrieval and memory write-back with a few manual conversations
