"""Import helpers (fictional demo, deliberately flawed)."""
import base64
import json
import pickle

import yaml


def load_session(cookie_value: str):
    # FLAW: pickle on data from a cookie
    return pickle.loads(base64.b64decode(cookie_value))


def load_mapping(uploaded: str):
    # FLAW: yaml.load with the full loader on an upload
    return yaml.load(uploaded, Loader=yaml.Loader)


def load_mapping_safe(uploaded: str):
    # SAFE LOOKALIKE: safe loader
    return yaml.safe_load(uploaded)


def load_layout(raw: str):
    # SAFE LOOKALIKE: JSON is data only
    return json.loads(raw)


def compute(expression: str):
    # FLAW: eval on a string supplied by the caller
    return eval(expression)
