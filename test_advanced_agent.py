import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from advanced_agent import AgentLimitError, ChipAgent, dispatch, payload_bytes


class Item(SimpleNamespace):
    def model_dump(self, **kwargs):
        return vars(self)


def call(name, args, call_id="call_1"):
    return Item(type="function_call", name=name, arguments=json.dumps(args), call_id=call_id)


def response(*items, text="", status="completed"):
    return SimpleNamespace(output=list(items), output_text=text, status=status,
                           usage=SimpleNamespace(input_tokens=100))


class AgentTests(unittest.TestCase):
    def agent(self, *responses, **limits):
        client = Mock()
        client.responses.create.side_effect = responses
        return ChipAgent(client, "mock-model", **limits), client

    def test_lookup_and_calculation(self):
        self.assertEqual(json.loads(dispatch("search_manual", '{"chip":"demo-01"}'))["page"], 2)
        self.assertEqual(json.loads(dispatch("calculate_wait", '{"wait_ms":10,"count":3}'))["total_ms"], 30)

    def test_invalid_arguments(self):
        for name, raw in [("unknown", "{}"), ("list_chips", "[]"), ("search_manual", "{"),
                          ("calculate_wait", '{"wait_ms":true,"count":3}'),
                          ("calculate_wait", '{"wait_ms":10,"count":0}')]:
            self.assertIn("error", json.loads(dispatch(name, raw)))

    def test_multi_step_and_call_ids(self):
        reasoning = Item(type="reasoning", id="rs_1", summary=[], encrypted_content="mock")
        agent, client = self.agent(response(reasoning, call("search_manual", {"chip":"DEMO-01"})),
                                   response(call("calculate_wait", {"wait_ms":10,"count":3}, "call_2")),
                                   response(text="30 ms; DEMO-01, page 2"))
        self.assertIn("30 ms", agent.ask("Three resets?"))
        self.assertEqual(agent.trace, ["search_manual", "calculate_wait"])
        inputs = client.responses.create.call_args_list[2].kwargs["input"]
        self.assertIn(reasoning.model_dump(), inputs)
        outputs = [i for i in inputs if i.get("type") == "function_call_output"]
        self.assertEqual([i["call_id"] for i in outputs], ["call_1", "call_2"])
        self.assertEqual(json.loads(outputs[1]["output"])["total_ms"], 30)
        self.assertEqual(agent.input_tokens, [100, 100, 100])

    def test_history(self):
        agent, client = self.agent(response(text="First"), response(text="Second"))
        agent.ask("One")
        agent.ask("Two")
        self.assertEqual(client.responses.create.call_args.kwargs["input"][:2],
                         [{"role":"user","content":"One"}, {"role":"assistant","content":"First"}])

    def test_evict_complete_turn(self):
        budget = payload_bytes([{"role":"user", "content":"New"}]) + 100
        agent, client = self.agent(response(text="OK"), budget_bytes=budget)
        agent.history = [{"role":"user","content":"x"*200}, {"role":"assistant","content":"old"}]
        agent.ask("New")
        self.assertEqual(client.responses.create.call_args.kwargs["input"], [{"role":"user","content":"New"}])

    def test_limits(self):
        agent, client = self.agent(budget_bytes=1)
        with self.assertRaises(AgentLimitError):
            agent.ask("Too large")
        client.responses.create.assert_not_called()
        agent, _ = self.agent(response(call("list_chips", {})), max_rounds=1)
        with self.assertRaises(AgentLimitError):
            agent.ask("List chips")
        agent, _ = self.agent(response(call("list_chips", {}), call("list_chips", {}, "call_2")), max_calls=1)
        with self.assertRaises(AgentLimitError):
            agent.ask("List chips")

    def test_incomplete_response(self):
        agent, _ = self.agent(response(status="incomplete"))
        with self.assertRaises(AgentLimitError):
            agent.ask("Question")
        self.assertEqual(agent.history, [])


if __name__ == "__main__":
    unittest.main()
