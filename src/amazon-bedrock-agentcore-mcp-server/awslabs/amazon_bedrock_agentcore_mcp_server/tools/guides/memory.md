# AgentCore Memory Guide

AgentCore Memory provides persistent context for agents across conversations.

## Adding Memory

```bash
agentcore add memory
```

Or with options:

```bash
agentcore add memory \
  --name SharedMemory \
  --strategies SEMANTIC,SUMMARIZATION \
  --expiry 30
```

| Flag                   | Description                                                           |
| ---------------------- | --------------------------------------------------------------------- |
| `--name <name>`        | Memory name                                                           |
| `--strategies <types>` | Comma-separated: SEMANTIC, SUMMARIZATION, USER_PREFERENCE, EPISODIC   |
| `--expiry <days>`      | Event expiry duration in days (default: 30, min: 7, max: 365)         |
| `--json`               | JSON output                                                           |

Memory is a top-level resource in the flat resource model. Memories are defined
in the `memories` array of `agentcore.json`.

## Memory Configuration

```json
{
  "memories": [
    {
      "type": "AgentCoreMemory",
      "name": "MyMemory",
      "eventExpiryDuration": 30,
      "strategies": [{ "type": "SEMANTIC" }, { "type": "SUMMARIZATION" }]
    }
  ]
}
```

Each memory gets an environment variable: `MEMORY_<NAME>_ID` (uppercase,
underscores). For example, a memory named `SharedMemory` produces
`MEMORY_SHAREDMEMORY_ID`.

## Memory Strategies

| Strategy          | Description                                            |
| ----------------- | ------------------------------------------------------ |
| `SEMANTIC`        | Vector-based similarity search for relevant context    |
| `SUMMARIZATION`   | Compressed conversation history                        |
| `USER_PREFERENCE` | Store user-specific preferences and settings           |
| `EPISODIC`        | Capture and reflect on meaningful interaction episodes  |

You can combine multiple strategies:

```json
{
  "strategies": [
    { "type": "SEMANTIC" },
    { "type": "SUMMARIZATION" },
    { "type": "USER_PREFERENCE" },
    { "type": "EPISODIC" }
  ]
}
```

### Strategy Options

Each strategy can have optional configuration:

```json
{
  "type": "SEMANTIC",
  "name": "custom_semantic",
  "description": "Custom semantic memory",
  "namespaces": ["/users/facts", "/users/preferences"]
}
```

| Field                  | Required      | Description                                                                 |
| ---------------------- | ------------- | --------------------------------------------------------------------------- |
| `type`                 | Yes           | Strategy type                                                               |
| `name`                 | No            | Custom name (defaults to `<memoryName>-<type>`)                             |
| `description`          | No            | Strategy description                                                        |
| `namespaces`           | No            | Array of namespace paths for scoping                                        |
| `reflectionNamespaces` | EPISODIC only | Namespaces for cross-episode reflections (must be a prefix of `namespaces`) |

## Using Memory with Strands Agents

For Strands agents created with memory, the CLI generates a `memory/session.py`
file that references the memory via environment variable.

### Switching Memory

To change which memory your agent uses, edit `app/<YourAgent>/memory/session.py`:

```python
# Before: using MyAgentMemory
MEMORY_ID = os.getenv("MEMORY_MYAGENTMEMORY_ID")

# After: switch to SharedMemory
MEMORY_ID = os.getenv("MEMORY_SHAREDMEMORY_ID")
```

Then redeploy: `agentcore deploy`

### Adding Memory to an Agent Without Memory

1. Add a memory to your project:

   ```bash
   agentcore add memory --name MyMemory --strategies SEMANTIC,SUMMARIZATION
   ```

2. Create the `memory/` directory in your agent:

   ```bash
   mkdir -p app/MyAgent/memory
   ```

3. Create `app/MyAgent/memory/session.py`:

   ```python
   import os
   from typing import Optional
   from bedrock_agentcore.memory.integrations.strands.config import (
       AgentCoreMemoryConfig,
       RetrievalConfig,
   )
   from bedrock_agentcore.memory.integrations.strands.session_manager import (
       AgentCoreMemorySessionManager,
   )

   MEMORY_ID = os.getenv("MEMORY_MYMEMORY_ID")
   REGION = os.getenv("AWS_REGION")

   def get_memory_session_manager(
       session_id: str, actor_id: str
   ) -> Optional[AgentCoreMemorySessionManager]:
       if not MEMORY_ID:
           return None

       retrieval_config = {
           f"/users/{actor_id}/facts": RetrievalConfig(
               top_k=3, relevance_score=0.5
           ),
           f"/summaries/{actor_id}/{session_id}": RetrievalConfig(
               top_k=3, relevance_score=0.5
           ),
       }

       return AgentCoreMemorySessionManager(
           AgentCoreMemoryConfig(
               memory_id=MEMORY_ID,
               session_id=session_id,
               actor_id=actor_id,
               retrieval_config=retrieval_config,
           ),
           REGION,
       )
   ```

4. Update `main.py` to use the session manager:

   ```python
   from memory.session import get_memory_session_manager

   def agent_factory():
       cache = {}
       def get_or_create_agent(session_id, user_id):
           key = f"{session_id}/{user_id}"
           if key not in cache:
               cache[key] = Agent(
                   model=load_model(),
                   session_manager=get_memory_session_manager(session_id, user_id),
                   system_prompt="You are a helpful assistant.",
                   tools=tools+[mcp_client]
               )
           return cache[key]
       return get_or_create_agent
   get_or_create_agent = agent_factory()

   @app.entrypoint
   async def invoke(payload, context):
       session_id = getattr(context, 'session_id', 'default-session')
       user_id = getattr(context, 'user_id', 'default-user')
       agent = get_or_create_agent(session_id, user_id)
   ```

5. Deploy: `agentcore deploy`

## --memory Shorthand Mapping

The `create` and `add agent` commands accept a `--memory` flag with shorthand
values:

| Shorthand          | Strategies Created                                                    |
| ------------------ | --------------------------------------------------------------------- |
| `none`             | No memory resource created                                            |
| `shortTerm`        | Memory with no strategies (session context via event expiry only)     |
| `longAndShortTerm` | SEMANTIC, USER_PREFERENCE, SUMMARIZATION, EPISODIC (with namespaces) |

Short-term memory provides basic conversation context within a session — events
are stored and expire after the configured duration, but no long-term extraction
or search is performed.

Long-and-short-term memory adds persistent strategies that extract facts,
preferences, summaries, and episodes from conversations, enabling cross-session
recall via semantic search.

## Event Expiry

Memory events expire after a configurable duration (7-365 days, default 30):

```json
{
  "type": "AgentCoreMemory",
  "name": "MyMemory",
  "eventExpiryDuration": 90,
  "strategies": [{ "type": "SEMANTIC" }]
}
```

## Removing Memory

```bash
agentcore remove memory --name SharedMemory
```

Then redeploy: `agentcore deploy`

## Key Points

- Memory requires deployment to test fully (not available in local dev)
- Each memory gets an environment variable: `MEMORY_<NAME>_ID`
- Strategies: SEMANTIC, SUMMARIZATION, USER_PREFERENCE, EPISODIC
- Event expiry: 7-365 days (default: 30)
- Multiple agents can share the same memory resource
