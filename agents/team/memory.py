"""Memory Agent: deterministic, no model calls.
Everything specific to this agent lives in this file."""
from agents.base import Role


ROLE = Role(
    'memory', 'Memory Agent',
    'Maintains project context from the message bus. Not model-driven.',
    (),
    (),
<<<<<<< HEAD
    uses_model=False,
    summary='Organizes project knowledge (no model calls)')
=======
    uses_model=False)
>>>>>>> de3e2e08183673b7df55545a31f9680fded6200f
