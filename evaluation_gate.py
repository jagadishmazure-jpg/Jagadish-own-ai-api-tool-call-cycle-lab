"""Evaluation gate: valid cycle completes; invalid/duplicate calls are contained."""
from tool_call_cycle import ToolCallCycle, validate_tool_call, ToolValidationError
actions=iter([{"tool_call":{"name":"get_weather","arguments":{"city":"Oslo"}}},{"final":"done"}])
checks=[ToolCallCycle().run(lambda m: next(actions),"x")["answer"]=="done"]
try:
    validate_tool_call({"name":"get_weather","arguments":{"city":"Oslo","admin":True}}); checks.append(False)
except ToolValidationError: checks.append(True)
call={"tool_call":{"name":"get_weather","arguments":{"city":"Oslo"}}}
acts=iter([call,dict(call),{"final":"done"}])
r=ToolCallCycle().run(lambda m: next(acts),"x")
checks.append(any("duplicate" in str(m.get("error","")) for m in r["messages"]))
print(f"tool-call-cycle gate: {sum(checks)}/{len(checks)} checks passed")
raise SystemExit(0 if all(checks) else 1)
