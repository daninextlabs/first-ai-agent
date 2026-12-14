# Build Your First AI Agent — DaniNextLabs DNL-002

A meeting-scheduler AI agent in plain Python and the Anthropic SDK: no framework.
It's the code from the video **DNL-002 · Build Your First AI Agent** on [@DaniNextLabs](https://www.youtube.com/@DaniNextLabs).

It finds a 30-minute slot for three people, then asks you before sending the invite.

## What's inside `agent.py`
| Part of an agent (DNL-001) | In the code |
|---|---|
| Goal | the request passed to `run_agent()` |
| Context | `SYSTEM`: working hours, preferences, rules |
| Tools | `read_calendar()`, `send_invite()` + their descriptions in `TOOLS` |
| State | the `messages` list, which grows on every step |
| Loop | `run_agent()`: decide → act → observe |

Safety rules:
- **Stop condition:** at most `MAX_STEPS` steps.
- **Retries with a limit:** a failing tool is retried at most `MAX_RETRIES` times, then the error goes back to the model.
- **Human approval:** tools in `NEEDS_APPROVAL` ask you first.

## Try it free (no API key)
```bash
python3 agent.py --demo
```
Demo mode swaps Claude for a fake model in `demo_model.py` that follows fixed rules. It's free and needs only Python 3 (no packages, no key), so you can watch the loop, the tools, the retries and the approval step. It is **not** a real AI: for that, use the steps below.

## Run it with Claude (step by step, macOS / Linux)

**You need:** Python 3.10 or newer (the Anthropic SDK requires it), and an Anthropic API key.

**1. Check Python**
```bash
python3 --version
```
If it prints `Python 3.10` or higher, you're ready. If not, install Python from python.org.

**2. Open this folder in the terminal**
```bash
cd path/to/first-ai-agent
```

**3. Create a virtual environment and install the SDK** (keeps this project's packages separate)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
On Windows, activate it with `.venv\Scripts\activate` instead.

**4. Get an API key**
Create one in the Claude Console at [platform.claude.com](https://platform.claude.com) → **API keys** → **Create key**. The account needs prepaid credit (Billing → Buy credits); one run of this agent costs a fraction of a cent.

**5. Give the key to the terminal** (only for this terminal window)
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```
Never put your key inside `agent.py` or commit it to GitHub.

**6. Run the agent**
```bash
python agent.py
```
You'll see the agent work step by step, something like:
```
[1] ACT      read_calendar({'person': 'me'})
[1] OBSERVE  ['Mon 09:00', 'Tue 10:00', 'Wed 11:00', 'Thu 15:30', 'Fri 13:00']
[2] ACT      read_calendar({'person': 'Ana'})
...
  Approve send_invite({'time_slot': 'Tue 10:00', 'attendees': [...]})? [y/N]
```
Type `y` and press Enter to send the (fake) invite, or just Enter to refuse.
The exact steps can vary between runs: the model decides them.

**7. Break it on purpose**
Open `agent.py`, set `SIMULATE_OUTAGE = True`, and run it again. Luis's calendar will fail; watch the retries and the honest report.

### If something goes wrong
| Error | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'anthropic'` | The virtual environment isn't active: run `source .venv/bin/activate`, then step 3 again. |
| `AuthenticationError` / `api_key` missing | Repeat step 5 in the same terminal window you run the agent from. |
| `NotFoundError` about the model | Model names change: put a current one from [docs.claude.com](https://docs.claude.com) in `MODEL` at the top of `agent.py`. |
| `Stopped: step limit reached.` | The agent hit `MAX_STEPS`: that's the stop condition working. Run it again or raise the limit. |

## Watch the series
1. [DNL-001 · AI Agents: How They Actually Work](https://www.youtube.com/watch?v=tItYfrilU8g)
2. DNL-002 · Build Your First AI Agent (premieres Dec 17, 2026 on [@DaniNextLabs](https://www.youtube.com/@DaniNextLabs))

## License
MIT: use it, change it, learn from it. See [LICENSE](LICENSE).

