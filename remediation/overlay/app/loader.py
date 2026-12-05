"""Import helpers (fictional demo). Remediated version: first-sprint fixes applied."""
import ast
import json

import yaml


def load_session(cookie_value: str):
    # FIXED: JSON instead of pickle
    return json.loads(cookie_value)


def load_mapping(uploaded: str):
    # FIXED: safe loader
    return yaml.safe_load(uploaded)


def load_mapping_safe(uploaded: str):
    return yaml.safe_load(uploaded)


def load_layout(raw: str):
    return json.loads(raw)


def compute(expression: str):
    # FIXED: literals only
    return ast.literal_eval(expression)
