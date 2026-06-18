"""Shopping Assistant – app package.

Re-exports the ADK ``App`` instance so the runtime can discover it via::

    from app import app
"""

from app.agent import app  # noqa: F401

__all__ = ["app"]
