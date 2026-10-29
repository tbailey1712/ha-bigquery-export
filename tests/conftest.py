"""Test setup: stub out HA modules whose dependencies aren't installed locally."""
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import homeassistant.components.recorder  # noqa: F401
except ImportError:
    _recorder = types.ModuleType("homeassistant.components.recorder")
    _recorder.get_instance = lambda hass: None
    sys.modules["homeassistant.components.recorder"] = _recorder
