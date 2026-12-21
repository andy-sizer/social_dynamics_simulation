"""API and invariant tests for the provisional V3 group registry."""
from dataclasses import FrozenInstanceError

from hypothesis import given, strategies as st
import pytest

from social_groups import GroupRegistry
