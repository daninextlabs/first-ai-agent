"""DNL-002 · Build Your First AI Agent — a meeting-scheduler agent in plain Python.

Goal, context, tools, state, and the decide → act → observe loop from DNL-001,
plus the three safety rules: a step limit, retries with a limit, and human approval.
Run:  pip install anthropic   ·   export ANTHROPIC_API_KEY=...   ·   python agent.py
Free demo (fake model, no key):   python agent.py --demo
"""
import sys
import time

if "--demo" in sys.argv:          # fake model: no API key, no cost
    from demo_model import DemoClient
    client = DemoClient()
else:
    import anthropic
    client = anthropic.Anthropic()
MODEL = "claude-sonnet-5-5"
MAX_STEPS = 10       # stop condition: never loop forever
MAX_RETRIES = 2      # retry a failing tool at most twice
SIMULATE_OUTAGE = False  # set True to watch the agent handle a broken tool

# --- Tools: plain functions (fake calendars so anyone can run this) ---
CALENDARS = {
    "me": ["Mon 09:00", "Tue 10:00", "Wed 11:00", "Thu 15:30", "Fri 13:00"],
    "ana": ["Mon 09:00", "Tue 10:00", "Tue 14:00", "Wed 11:00", "Thu 15:30", "Fri 09:30"],
    "luis": ["Tue 10:00", "Wed 16:00", "Thu 15:30", "Fri 13:00"],
}

def read_calendar(person):
    if SIMULATE_OUTAGE and person.lower() == "luis":
        raise ConnectionError("503 service unavailable")
    if person.lower() not in CALENDARS:
        return f"No calendar found for {person}."
    return CALENDARS[person.lower()]

def send_invite(time_slot, attendees):
    return f"Invite sent for {time_slot} to {', '.join(attendees)}"

TOOLS = [
    {"name": "read_calendar",
     "description": "Return one person's open 30-minute slots for next week.",
     "input_schema": {"type": "object",
                      "properties": {"person": {"type": "string"}},
                      "required": ["person"]}},
    {"name": "send_invite",
     "description": "Send a meeting invite to the attendees for one time slot.",
     "input_schema": {"type": "object",
                      "properties": {"time_slot": {"type": "string"},
                                     "attendees": {"type": "array", "items": {"type": "string"}}},
                      "required": ["time_slot", "attendees"]}},
]
FUNCTIONS = {"read_calendar": read_calendar, "send_invite": send_invite}
NEEDS_APPROVAL = {"send_invite"}

# --- Context: what the model should know on every step ---
SYSTEM = ("You schedule meetings. Working hours are 9:00-18:00 and the user prefers mornings. "
          "Use the tools to check calendars before proposing a time. "
          "If a tool keeps failing, stop and report what you could not verify. Never guess.")


def run_tool(name, args):
    """Act: run one tool, with human approval and retries."""
    if name in NEEDS_APPROVAL:
        if input(f"  Approve {name}({args})? [y/N] ").strip().lower() != "y":
            return "The user did not approve this action."
    error = ""
    for attempt in range(MAX_RETRIES + 1):
        try:
            return str(FUNCTIONS[name](**args))
        except Exception as e:
            error = f"Error: {e}"
            print(f"  RETRY {attempt + 1}/{MAX_RETRIES}  {error}" if attempt < MAX_RETRIES else f"  {error}")
            if attempt < MAX_RETRIES:
                time.sleep(2)
    return f"{error} (gave up after {MAX_RETRIES} retries)"


def run_agent(goal):
    messages = [{"role": "user", "content": goal}]          # state
    for step in range(1, MAX_STEPS + 1):
        # Decide: the model reads the goal, context and state, and picks the next step
        response = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM,
                                          tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")
        results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"[{step}] ACT      {block.name}({block.input})")
                output = run_tool(block.name, block.input)     # act
                print(f"[{step}] OBSERVE  {output}")
                results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
        messages.append({"role": "user", "content": results})  # observe → back into state
    return "Stopped: step limit reached."


if __name__ == "__main__":
    print(run_agent("Find a 30-minute slot next week for me, Ana, and Luis, then send the invite."))
