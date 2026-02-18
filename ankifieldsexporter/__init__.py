"""Anki Fields Exporter add-on entrypoint."""

from __future__ import annotations

import importlib
import importlib.util

if importlib.util.find_spec("aqt"):
    ui_module = importlib.import_module("ankifieldsexporter.ui")
    ui_module.register_menu_action()
