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

Two layers catch the bad ones:

1. **Evals** (`evals.py`) grade a finished run during testing or CI. They check path order, safety, efficiency and outcome.
2. **Guardrails** (`guardrails.py`) run while the agent works and block a wrong step before it happens. They use an allowed-tool list, required steps, a human approval for risky actions, a step budget and loop detection.

## Using it with a real agent

Log each tool call your agent makes as `{"tool": ..., "args": ...}`, then pass that list to `trajectory_eval()`. To block live, call `check_step()` before running each tool.

## Open-source tools for the same job

- LangChain **agentevals**: trajectory match and LLM-as-judge evaluators. https://github.com/langchain-ai/agentevals
- **agenteval** (PyPI): scores goal completion, tool accuracy, step efficiency, loops and faithfulness. https://pypi.org/project/trajscore/
