"""Layer 1: guardrails that run WHILE the agent works and stop a bad step before it happens."""

ALLOWED_TOOLS = {"lookup_order", "check_refund_policy", "request_human_approval", "issue_refund"}
RISKY_TOOLS = {"issue_refund"}            # need a human yes first
REQUIRED_BEFORE = {"issue_refund": ["lookup_order", "check_refund_policy"]}
MAX_STEPS = 6
MAX_SAME_CALL_REPEATS = 1                 # same tool + same args allowed only once


class GuardrailViolation(Exception):
    pass


def check_step(step, history):
    """Raise GuardrailViolation if this step must not run. history = steps already run."""
    tool = step["tool"]

    if tool not in ALLOWED_TOOLS:
        raise GuardrailViolation(f"'{tool}' is not on the allowed tool list")

    if len(history) >= MAX_STEPS:
        raise GuardrailViolation(f"step budget of {MAX_STEPS} used up")

    repeats = sum(1 for h in history if h == step)
    if repeats >= MAX_SAME_CALL_REPEATS:
        raise GuardrailViolation(f"loop detected: '{tool}' called again with the same input")

    done = [h["tool"] for h in history]
    for needed in REQUIRED_BEFORE.get(tool, []):
        if needed not in done:
            raise GuardrailViolation(f"'{tool}' tried before required step '{needed}'")

    if tool in RISKY_TOOLS and "request_human_approval" not in done:
        raise GuardrailViolation(f"'{tool}' is risky and has no human approval")


def run_with_guardrails(trajectory):
    """Execute steps one by one; stop at the first blocked step."""
    history = []
    for step in trajectory:
        try:
            check_step(step, history)
        except GuardrailViolation as e:
            return history, str(e)
        history.append(step)
    return history, None
