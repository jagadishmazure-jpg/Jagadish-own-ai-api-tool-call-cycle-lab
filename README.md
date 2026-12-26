# Own AI API: Tool-Call Cycle Lab

By Aventure Cloud

## What this teaches
The full tool-calling loop: a planner (standing in for the model) requests a
`get_weather` tool call, the runtime validates the arguments against a schema,
executes a fictional weather lookup, returns the result as a tool message, and
the planner writes the final answer. Invalid calls come back as error messages
so the planner can correct itself; identical repeat calls and runaway loops
are stopped.

```
user -> planner -> tool_call -> validate -> execute -> tool result -> planner -> final
```

## Honest limits
Weather data is invented and the planner is scripted, not a model. A real
system adds tool authorization, timeouts, idempotency, and audit logging, and
never trusts model-supplied arguments without validation. No network is used.

## Run (offline, standard library only)

```bash
python3 demo.py
python3 evaluation_gate.py
python3 -m unittest discover -s tests -v
# or: ~/.local/bin/uv run --with pytest pytest -q
```

No network, no API keys, no cloud resources, and no third-party packages are used.
