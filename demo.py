from tool_call_cycle import ToolCallCycle
actions=iter([{"tool_call":{"name":"get_weather","arguments":{"city":"Austin"}}},
              {"final":"Austin is sunny at 31 degrees Celsius (fictional data)."}])
result=ToolCallCycle().run(lambda messages: next(actions),"What is the weather in Austin?")
for m in result["messages"]: print(m)
assert result["tool_used"] and result["answer"]
print("demo ok (scripted planner, fictional weather, offline)")
