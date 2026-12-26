import unittest
from tool_call_cycle import *
def scripted(actions):
    it=iter(actions); return lambda messages: next(it)
class TestToolCallCycle(unittest.TestCase):
    def test_weather_metric(self):
        self.assertEqual(get_weather("Austin"),{"city":"Austin","temperature":31,"units":"celsius","condition":"sunny"})
    def test_weather_imperial_conversion(self):
        self.assertEqual(get_weather("oslo","imperial")["temperature"],39.2)
    def test_unknown_city(self):
        with self.assertRaises(ToolValidationError): get_weather("Atlantis")
    def test_validate_ok_defaults_units(self):
        self.assertEqual(validate_tool_call({"name":"get_weather","arguments":{"city":"Oslo"}}),
                         {"city":"Oslo","units":"metric"})
    def test_validate_json_string_arguments(self):
        a=validate_tool_call({"name":"get_weather","arguments":'{"city":"Oslo","units":"imperial"}'})
        self.assertEqual(a["units"],"imperial")
    def test_unknown_tool_rejected(self):
        with self.assertRaises(ToolValidationError): validate_tool_call({"name":"delete_all","arguments":{}})
    def test_missing_city_rejected(self):
        with self.assertRaises(ToolValidationError): validate_tool_call({"name":"get_weather","arguments":{}})
    def test_bad_units_rejected(self):
        with self.assertRaises(ToolValidationError):
            validate_tool_call({"name":"get_weather","arguments":{"city":"Oslo","units":"kelvin"}})
    def test_extra_argument_rejected(self):
        with self.assertRaises(ToolValidationError):
            validate_tool_call({"name":"get_weather","arguments":{"city":"Oslo","admin":True}})
    def test_bad_json_arguments_rejected(self):
        with self.assertRaises(ToolValidationError):
            validate_tool_call({"name":"get_weather","arguments":"{oops"})
    def test_full_cycle(self):
        planner=scripted([{"tool_call":{"name":"get_weather","arguments":{"city":"Austin"}}},
                          {"final":"Austin is sunny at 31C."}])
        r=ToolCallCycle().run(planner,"Weather in Austin?")
        self.assertEqual(r["answer"],"Austin is sunny at 31C."); self.assertTrue(r["tool_used"])
    def test_tool_result_in_transcript(self):
        planner=scripted([{"tool_call":{"name":"get_weather","arguments":{"city":"Oslo"}}},{"final":"done"}])
        r=ToolCallCycle().run(planner,"x")
        self.assertTrue(any(m.get("role")=="tool" and "content" in m for m in r["messages"]))
    def test_invalid_call_then_correction(self):
        planner=scripted([{"tool_call":{"name":"get_weather","arguments":{"units":"metric"}}},
                          {"tool_call":{"name":"get_weather","arguments":{"city":"Oslo"}}},
                          {"final":"Oslo done"}])
        r=ToolCallCycle().run(planner,"x"); self.assertEqual(r["answer"],"Oslo done")
        self.assertTrue(any("error" in m for m in r["messages"]))
    def test_duplicate_call_blocked(self):
        call={"tool_call":{"name":"get_weather","arguments":{"city":"Oslo"}}}
        planner=scripted([call,dict(call),{"final":"done"}])
        r=ToolCallCycle().run(planner,"x")
        self.assertTrue(any("duplicate" in str(m.get("error","")) for m in r["messages"]))
    def test_max_steps_stops_loop(self):
        planner=lambda messages: {"tool_call":{"name":"get_weather",
            "arguments":{"city":"Oslo","units":"metric" if len(messages)%2 else "imperial"}}}
        r=ToolCallCycle(max_steps=3).run(planner,"x")
        self.assertIsNone(r["answer"]); self.assertEqual(r["error"],"max_steps exceeded")
    def test_direct_final_without_tool(self):
        r=ToolCallCycle().run(scripted([{"final":"hello"}]),"hi")
        self.assertFalse(r["tool_used"]); self.assertEqual(r["steps"],1)
    def test_empty_final_rejected(self):
        with self.assertRaises(ToolValidationError):
            ToolCallCycle().run(scripted([{"final":"  "}]),"hi")
    def test_bad_planner_action_rejected(self):
        with self.assertRaises(ToolValidationError):
            ToolCallCycle().run(scripted([{"surprise":1}]),"hi")
    def test_bad_max_steps(self):
        with self.assertRaises(ValueError): ToolCallCycle(max_steps=0)
    def test_city_case_and_space_normalized(self):
        self.assertEqual(get_weather("  HYDERABAD ")["city"],"Hyderabad")
if __name__=="__main__": unittest.main()
