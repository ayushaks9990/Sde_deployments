"""Read-only deployment check: python -m scripts.verify_render API_URL MONITOR_URL"""
import argparse
import json
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.request import urlopen


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.modules = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("type") == "module" and attrs.get("src"):
            self.modules.append(attrs["src"])


def verify(origin):
    base = origin.rstrip("/") + "/"
    with urlopen(base, timeout=120) as response:
        parser = Assets()
        parser.feed(response.read().decode())
    if not parser.modules:
        raise ValueError(f"{base} did not serve a built React page")
    for module in parser.modules:
        with urlopen(urljoin(base, module), timeout=120) as response:
            if "javascript" not in response.headers.get_content_type() or not response.read(1):
                raise ValueError(f"{module} did not return JavaScript")
    for path, required in [("health", "ready"), ("orders?size=1", "items"),
<<<<<<< HEAD
                           ("kafka/stats", "partitions"), ("generator/status", "allowed"),
                           ("stats", "status")]:
=======
<<<<<<< HEAD
                           ("kafka/stats", "partitions"), ("generator/status", "allowed"),
                           ("stats", "status")]:
=======
                           ("kafka/stats", "partitions"), ("stats", "status")]:
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
        with urlopen(urljoin(base, "api/" + path), timeout=120) as response:
            payload = json.load(response)
        if required not in payload or (required == "ready" and not payload[required]):
            raise ValueError(f"{base}api/{path} returned an unexpected response")
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
        if path == "kafka/stats":
            expected = {"orders." + name for name in
                        ("electronics", "clothing", "grocery", "completed", "failed")}
            missing = sorted(topic for topic in expected if not payload["partitions"].get(topic))
            if missing:
                raise ValueError(f"{base} Kafka metadata missing for {', '.join(missing)}. "
                                 "Check topics, broker address, SASL credentials and CA certificate.")
<<<<<<< HEAD
=======
=======
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
    print(f"PASS {base} serves the dashboard assets, API health, orders and statistics.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origins", nargs="+")
    for origin in parser.parse_args().origins:
        verify(origin)
