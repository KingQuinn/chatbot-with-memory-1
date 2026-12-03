# Chatbot With Memory

A simple Python agent with long-term memory using `mem0`, configured to use a local `Qdrant` instance running in Docker as its vector store.

## Overview

This project is a small memory-enabled agent built around a simple single-file app:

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

