"""Isolated CVE trial fixture, patched revision."""
import yaml


def load_trial_config(text):
    return yaml.safe_load(text)
