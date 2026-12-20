# How to make sure an AI agent follows the right path

Small demo for the Autonomy Unlocked Short. Python 3.8+, no installs, no API key.

```
python run_demo.py
```

## The idea

Checking only the final answer is not enough. An agent can reach the right result by a wrong or unsafe path.

The demo has three agents doing the same task, a refund for order 123:

| Agent | What it does | Outcome check | Path check |
|---|---|---|---|
| good_agent | look up order, check policy, get approval, refund | 100% | PASS |
| shortcut_agent | refunds straight away and skips every check | 100% | FAIL |
| looping_agent | repeats a step and calls a forbidden tool | 100% | FAIL |
| double_refund | right path, refunds twice | 100% | PASS (state diff catches it) |
| silent_failure | right path, refund never landed | 100% | PASS (state diff catches it) |

Three layers catch the bad ones:

1. **Evals** (`evals.py`) grade a finished run during testing or CI. They check path order, safety, efficiency and outcome.
2. **Guardrails** (`guardrails.py`) run while the agent works and block a wrong step before it happens. They use an allowed-tool list, required steps, a human approval for risky actions, a step budget and loop detection.
3. **State diff** (`state_diff.py`) reads the database back after the run and compares it with the one change the task should make: order 123 refunded exactly once, nothing else touched. Don't trust what the agent says it did; check what actually changed.

Two more agents show why the third layer matters:

| Agent | What happens | Path eval | State diff |
|---|---|---|---|
| double_refund | right path, but retries the refund with a different note | PASS | FAIL: 2 refunds |
| silent_failure | right path, says "done", but the refund call failed on the server | PASS | FAIL: 0 refunds |

And `shortcut_agent` passes the state diff, because its data ends up fine; only the path check catches it. No single layer catches everything.

The state diff layer was suggested by Naveen Y in the LinkedIn discussion on this demo. Thank you!

## Using it with a real agent

Log each tool call your agent makes as `{"tool": ..., "args": ...}`, then pass that list to `trajectory_eval()`. To block live, call `check_step()` before running each tool. For the state diff, snapshot the records the task may touch before the run, read them again after, and compare with what should have changed.

## Open-source tools for the same job

- LangChain **agentevals**: trajectory match and LLM-as-judge evaluators. https://github.com/langchain-ai/agentevals
- **agenteval** (PyPI): scores goal completion, tool accuracy, step efficiency, loops and faithfulness. https://pypi.org/project/trajscore/
