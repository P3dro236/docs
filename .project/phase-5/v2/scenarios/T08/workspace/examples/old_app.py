"""An installed application. It is not ours and will not change."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import notify


class Printer(notify.Transport):
    def deliver(self, message):
        print("sent", message)


print(notify.Client(Printer(), 2).send("hello"))
