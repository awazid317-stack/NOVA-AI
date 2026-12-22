# NOVA AI — Project Documentation

NOVA AI is a personal AI assistant built with **LangChain**, **LangGraph**, and **Google Gemini**. It provides a command-line interface and a Streamlit chat interface, with conversation history scoped by thread and a small local store for memories explicitly approved by the user.

> This document describes the repository as it currently exists. It does not imply that planned features such as specialized agents, tool calling, retrieval-augmented generation, or a production API have already been implemented.

## 1. Project at a glance

| Area | Current implementation |
| --- | --- |
| Language | Python |
| LLM provider | Google Gemini through `langchain-google-genai` |
| Default model | `gemini-2.5-flash` (overridable with `GEMINI_MODEL`) |
| Orchestration | LangGraph |
| Prompt and model chain | LangChain |
| User interface | Streamlit |
| Conversation checkpointing | LangGraph `InMemorySaver` |
| User-approved memory | Local JSON file: `.nova_memory.json` |

## 2. Current features

- Chat with NOVA AI using either the terminal or browser-based Streamlit interface.
- Maintain separate conversation histories using a unique `thread_id` for each chat.
- Start a fresh conversation from the CLI with `clear` or from the Streamlit sidebar with **New chat**.
- Explicitly save user-approved notes through the Streamlit **Remember** form.
- View and remove saved notes from the Streamlit sidebar.
- Avoid automatically saving ordinary conversation content as long-term memory.

## 3. Repository structure

```text
NOVA-AI/
├── agents/
│   └── general_agent.py       # General-purpose LLM agent node
├── graph/
│   ├── graph.py               # LangGraph construction and compilation
│   └── state.py               # Shared graph state definition
├── tests/
│   └── test_memory.py         # Memory persistence and deletion tests
├── assistant_service.py      # Shared interface logic for the UI
├── config.py                 # Environment-based configuration
├── llm.py                    # Google Gemini model factory
├── main.py                   # Command-line application
├── memory.py                 # Local persistent memory store
├── prompts.py                # General assistant prompt
├── requirements.txt          # Python dependencies
├── streamlit_app.py          # Streamlit application
└── README.md
```

## 4. Architecture and request flow

Both interfaces use `NovaAssistant` from `assistant_service.py` (the CLI currently invokes the graph directly). The graph contains one node, `general_agent`, connected from `START` to `END`.

### Streamlit flow

1. The Streamlit app initializes a `NovaAssistant`, a thread ID, and a message list in `st.session_state`.
2. A submitted prompt is displayed in the chat and passed to `NovaAssistant.reply()`.
3. The service loads the saved memory context for the configured memory user and invokes the graph with the current thread ID.
4. LangGraph appends the new messages to that thread's checkpointed conversation state.
5. The general agent formats the system prompt with the approved memory context and invokes the configured Gemini model.
6. The response is returned to Streamlit and displayed in the chat.

### CLI flow

1. `main.py` builds the graph and creates a new UUID-based thread ID.
2. Each non-empty user message is wrapped in a `HumanMessage` and sent to the graph.
3. The graph result's `output` is printed in the terminal.
4. Enter `clear` to create a new thread, or `exit`, `quit`, or `bye` to leave.

### Graph state

The `Graphstate` TypedDict contains:
- `messages`: LangChain messages, accumulated with LangGraph's `add_messages` reducer.
- `memory`: approved memory text supplied for the current invocation.
- `output`: the assistant's response text.

### Memory lifecycle

The `MemoryStore` stores notes in `.nova_memory.json`, grouped by a user ID. It normalizes whitespace, avoids case-insensitive duplicates, and supports removing notes whose words match a supplied query. Writes use a temporary file followed by an atomic replacement.

Only notes explicitly submitted through the **Remember** form are saved. The current service uses the fixed memory key `default`; this is a single-user-oriented implementation, not account-level multi-user isolation.

## 5. Technology stack

- **Python** — application language.
- **LangChain Core** — message types and prompt composition.
- **LangChain Google GenAI** — Gemini chat model integration.
- **LangGraph** — stateful graph execution and thread-scoped checkpoints.
- **Streamlit** — interactive browser UI and session state.
- **python-dotenv** — loading environment variables from a local `.env` file.
- **Pydantic / typing extensions** — dependency support and typed graph state.

The exact dependency list is maintained in `requirements.txt`.

## 6. Setup

### Prerequisites

- Python installed and available from the terminal.
- A Google AI Studio API key with access to the selected Gemini model.
- Git, if cloning the repository.

### Clone and install

```bash
git clone https://github.com/awazid317-stack/NOVA-AI.git
cd NOVA-AI

python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**
```powershell
.venv\\Scripts\\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_ai_studio_api_key
GEMINI_MODEL=gemini-2.5-flash
```

`GOOGLE_API_KEY` is required to authenticate with Google Gemini. `GEMINI_MODEL` is optional; the code defaults to `gemini-2.5-flash` when it is not set.

Keep `.env` private. Do not commit API keys or other secrets.

## 7. Run NOVA AI

### Command-line interface

```bash
python main.py
```

Available commands:
- `clear` — begin a new conversation thread.
- `exit`, `quit`, or `bye` — end the session.

### Streamlit interface

```bash
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit in your browser. Use **New chat** to start a separate thread. Use the sidebar form to save an approved memory and the delete control beside a saved note to remove it.

## 8. Tests

The repository includes tests for the local memory store:

```bash
python -m pytest tests/test_memory.py
```

The tests cover persistence across store instances, case-insensitive duplicate prevention, and selective memory removal. These tests do not validate live Gemini API connectivity or the complete Streamlit interaction.

## 9. Configuration and local data

| Item | Purpose |
| --- | --- |
| `.env` | Local API key and optional model selection |
| `.nova_memory.json` | User-approved notes persisted locally |
| `thread_id` | Separates conversation histories in the LangGraph checkpointer |
| `st.session_state` | Holds the Streamlit assistant instance, active thread, and displayed messages |

Do not commit local secrets or private memory data. The memory file may contain personal notes and should be treated as private user data.

## 10. Current scope and limitations

- The graph currently has one general-purpose agent node; it does not yet route between specialized agents.
- The graph uses `InMemorySaver`, so conversation checkpoints are held in process memory and are not durable across application restarts.
- Long-term approved notes are stored locally in a JSON file. The current fixed memory user ID is not suitable for multi-user deployment without an authentication and isolation design.
- The project currently exposes CLI and Streamlit interfaces; a FastAPI service or public API is not part of the current implementation.
- No retrieval-augmented generation, external tool execution, image generation, or automated self-learning workflow is documented as implemented in the current code.

## 11. Potential next steps

These are possible future improvements, not existing features:

1. Add authenticated user identities and isolate memory by user.
2. Add durable conversation checkpoint storage.
3. Introduce specialized LangGraph agents and explicit routing only when supported by clear use cases.
4. Add controlled tool integrations with input validation and error handling.
5. Add broader tests for graph behavior, service behavior, and UI flows.
6. Add a FastAPI interface if NOVA AI needs to serve other clients.
7. Add deployment configuration, observability, and operational safeguards before public hosting.

## 12. License and contributions

Refer to the repository's license and contribution guidance, if present, before redistributing or contributing changes. Keep changes focused, avoid committing secrets or local memory files, and update this document when the implementation changes.
