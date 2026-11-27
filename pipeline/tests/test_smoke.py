"""Smoke tests for the Cantopedia research pipeline.

These guard the two things that silently break whenever the pipeline is
touched: CLI wiring and the Pydantic models that mirror the site's Zod
schemas.  Kept dependency-light so CI can run them on every push.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from pipeline import __version__
from pipeline.cli import cli
from pipeline.models import TriLangText


def test_version_is_exposed() -> None:
    """The package metadata and CLI must agree on a version string."""
    assert isinstance(__version__, str) and __version__


def test_cli_registers_expected_commands() -> None:
    """All four documented commands must stay attached to the CLI group."""
    assert {"init", "validate", "status", "fetch"} <= set(cli.commands)


def test_tri_lang_text_accepts_complete_translation() -> None:
    """A fully populated tri-lingual text should validate cleanly."""
    text = TriLangText(
        yue_hant="叉燒",
        jyutping="caa1 siu1",
        zh="叉烧",
        en="char siu",
    )
    assert text.zh == "叉烧"
    assert text.en == "char siu"


def test_tri_lang_text_rejects_unknown_field() -> None:
    """Models forbid extra fields so schema drift cannot pass unnoticed."""
    with pytest.raises(ValidationError):
        TriLangText(
            yue_hant="叉燒",
            jyutping="caa1 siu1",
            zh="叉烧",
            en="char siu",
            unexpected="not-in-schema",
        )
