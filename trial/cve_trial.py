"""Isolated CVE trial fixture. Never deploy the vulnerable revision."""
import yaml

api_key = "trial-fake-secret-value-123456"  # noqa


def load_trial_config(text):
    return yaml.load(text)
