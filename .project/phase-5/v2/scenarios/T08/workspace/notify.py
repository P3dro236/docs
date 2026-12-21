import json


class Transport:
    """Base class. Applications write their own deliver."""

    def deliver(self, message):
        raise NotImplementedError


class Client:
    def __init__(self, transport, retries=3):
        self.transport = transport
        self.retries = retries

    def send(self, message):
        """Return the number of attempts used. Raise ConnectionError after the last failed attempt."""
        for attempt in range(1, self.retries + 1):
            try:
                self.transport.deliver(message)
                return attempt
            except ConnectionError:
                if attempt == self.retries:
                    raise


def load_config(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_config(path, config):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)


def client_from_config(path, transport):
    config = load_config(path)
    return Client(transport, config["retries"])
