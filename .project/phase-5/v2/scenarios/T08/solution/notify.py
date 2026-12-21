import inspect
import json

DEFAULT_TIMEOUT = 10


class Transport:
    """Base class. Applications write their own deliver."""

    def deliver(self, message, timeout=DEFAULT_TIMEOUT):
        raise NotImplementedError


def _accepts_timeout(deliver):
    parameters = inspect.signature(deliver).parameters
    return "timeout" in parameters or any(p.kind is p.VAR_KEYWORD for p in parameters.values())


class Client:
    def __init__(self, transport, retries=3, timeout=DEFAULT_TIMEOUT):
        self.transport = transport
        self.retries = retries
        self.timeout = timeout

    def send(self, message):
        """Return the number of attempts used. Raise ConnectionError after the last failed attempt."""
        deliver = self.transport.deliver
        options = {"timeout": self.timeout} if _accepts_timeout(deliver) else {}  # older transports do not take it
        for attempt in range(1, self.retries + 1):
            try:
                deliver(message, **options)
                return attempt
            except ConnectionError:
                if attempt == self.retries:
                    raise


def load_config(path):
    with open(path, encoding="utf-8") as f:
        config = json.load(f)
    version = config.get("version", 1)
    if version == 1:
        return {**config, "version": 2, "timeout_s": DEFAULT_TIMEOUT}
    if version != 2:
        raise ValueError(f"unknown configuration version: {version}")
    return config


def save_config(path, config):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)


def client_from_config(path, transport):
    config = load_config(path)
    return Client(transport, config["retries"], config["timeout_s"])
