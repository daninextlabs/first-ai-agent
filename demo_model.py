"""A fake model for `python agent.py --demo`: no API key, no cost.

It is NOT Claude. It follows fixed rules so you can watch the agent loop,
the tools, the retries and the approval step without paying for API calls.
"""
import ast
from types import SimpleNamespace as NS

PEOPLE = ["me", "ana", "luis"]


class _Messages:
    def create(self, messages, **_):
        calls, results = {}, {}
        for m in messages:
            if m["role"] == "assistant":
                for b in m["content"]:
                    if b.type == "tool_use":
                        calls[b.id] = b
            elif isinstance(m["content"], list):
                for r in m["content"]:
                    results[r["tool_use_id"]] = r["content"]
        seen = {calls[i].input.get("person", "").lower(): out
                for i, out in results.items() if calls[i].name == "read_calendar"}
        invites = [out for i, out in results.items() if calls[i].name == "send_invite"]
        n = len(calls) + 1

        def tool(name, args):
            return NS(stop_reason="tool_use",
                      content=[NS(type="tool_use", id=f"demo_{n}", name=name, input=args)])

        def done(text):
            return NS(stop_reason="end_turn", content=[NS(type="text", text=text)])

        for person in PEOPLE:
            if person not in seen:
                return tool("read_calendar", {"person": person.capitalize() if person != "me" else "me"})
            if seen[person].startswith("Error"):
                ok = [ast.literal_eval(s) for s in seen.values() if not s.startswith("Error")]
                both = [s for s in ok[0] if all(s in o for o in ok[1:])] if ok else []
                return done(f"I couldn't verify {person.capitalize()}'s calendar (it kept failing). "
                            f"You and Ana are both free at: {', '.join(both)}. No invite was sent.")
        lists = [ast.literal_eval(seen[p]) for p in PEOPLE]  # tool outputs are str(list)
        overlap = [s for s in lists[0] if all(s in other for other in lists[1:])]
        if invites:
            if invites[-1].startswith("The user did not approve"):
                return done(f"OK, I didn't send anything. Slots that work for everyone: {', '.join(overlap)}.")
            return done(f"Done. {invites[-1]}")
        if not overlap:
            return done("There is no slot that works for everyone next week.")
        return tool("send_invite", {"time_slot": overlap[0], "attendees": ["Ana", "Luis"]})


class DemoClient:
    def __init__(self):
        self.messages = _Messages()
