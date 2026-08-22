"""Shared fixtures for the decision-engine test suite."""

from __future__ import annotations

import pytest

from app.services.policy import PolicyConfig, load_policy


@pytest.fixture(scope="session")
def load_default_policy() -> PolicyConfig:
    """Canonical policy from data/policies/default.yml (loaded once)."""
    return load_policy()
