"""Validated tool-call cycle with a fictional weather tool."""
import json

__all__ = ["get_weather","validate_tool_call","ToolCallCycle","ToolValidationError","WEATHER"]
class ToolValidationError(ValueError): pass
WEATHER = {"austin":{"temp_c":31,"condition":"sunny"},
           "oslo":{"temp_c":4,"condition":"light rain"},
           "hyderabad":{"temp_c":34,"condition":"humid"}}
UNITS = {"metric","imperial"}

def get_weather(city, units="metric"):
    key = str(city).strip().lower()
    if key not in WEATHER:
        raise ToolValidationError(f"no fictional weather for city {city!r}")
    temp_c = WEATHER[key]["temp_c"]
    if units == "imperial":
        return {"city":key.title(),"temperature":round(temp_c*9/5+32,1),
                "units":"fahrenheit","condition":WEATHER[key]["condition"]}
    return {"city":key.title(),"temperature":temp_c,"units":"celsius",
            "condition":WEATHER[key]["condition"]}

def validate_tool_call(call):
    """Schema-check one planner tool call; returns normalized arguments."""
    if not isinstance(call, dict): raise ToolValidationError("tool call must be an object")
    if call.get("name") != "get_weather":
        raise ToolValidationError(f"unknown tool: {call.get('name')!r}")
    args = call.get("arguments")
    if isinstance(args, str):
        try: args = json.loads(args)
        except json.JSONDecodeError: raise ToolValidationError("arguments are not valid JSON") from None
    if not isinstance(args, dict): raise ToolValidationError("arguments must be an object")
    extra = set(args) - {"city","units"}
    if extra: raise ToolValidationError(f"unexpected arguments: {sorted(extra)}")
    city = args.get("city")
    if not isinstance(city, str) or not city.strip():
        raise ToolValidationError("city is required and must be text")
    units = args.get("units","metric")
    if units not in UNITS: raise ToolValidationError(f"units must be one of {sorted(UNITS)}")
    return {"city":city.strip(),"units":units}

class ToolCallCycle:
    def __init__(self, max_steps=4):
        if max_steps <= 0: raise ValueError("max_steps must be positive")
        self.max_steps = max_steps
    def run(self, planner, user_prompt):
        """planner(messages) -> {"tool_call": {...}} or {"final": "text"}."""
        messages = [{"role":"user","content":user_prompt}]
        seen_calls = set(); tool_used = False
        for step in range(1, self.max_steps+1):
            action = planner(list(messages))
            if not isinstance(action, dict):
                raise ToolValidationError("planner must return an object")
            if "final" in action:
                if not str(action["final"]).strip():
                    raise ToolValidationError("final answer is empty")
                messages.append({"role":"assistant","content":action["final"]})
                return {"answer":action["final"],"messages":messages,
                        "steps":step,"tool_used":tool_used}
            if "tool_call" not in action:
                raise ToolValidationError("planner must return tool_call or final")
            call = action["tool_call"]
            fingerprint = json.dumps(call, sort_keys=True, default=str)
            messages.append({"role":"assistant","tool_call":call})
            if fingerprint in seen_calls:
                messages.append({"role":"tool","error":"duplicate tool call blocked (loop)"})
                continue
            seen_calls.add(fingerprint)
            try:
                args = validate_tool_call(call)
                result = get_weather(**args); tool_used = True
                messages.append({"role":"tool","name":"get_weather","content":result})
            except ToolValidationError as e:
                messages.append({"role":"tool","error":str(e)})
        return {"answer":None,"messages":messages,"steps":self.max_steps,
                "tool_used":tool_used,"error":"max_steps exceeded"}
