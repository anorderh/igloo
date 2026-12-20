"""Refresh the bundled Lucide collection. Pass a local source tarball for offline use."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
from urllib.request import urlopen

VERSION = "0.468.0"
URL = f"https://codeload.github.com/lucide-icons/lucide/tar.gz/refs/tags/{VERSION}"
SHA256 = "91cda05023eae90e2cb8a52c0b1abedd5ebad1bdbbadcde76f01aab652828691"
DEST = Path(__file__).resolve().parents[1] / "src/igloo/gui/icons"
GROUPS = {
    "Development": """terminal code code-xml braces bug git-branch git-commit-horizontal
        git-merge git-pull-request database server binary package blocks container
        regex webhook workflow file-code laptop""",
    "Files": """folder folder-open folder-code folder-heart folder-lock file files
        file-text file-image archive download upload save paperclip trash-2""",
    "Internet": """globe earth link cloud cloud-download wifi network mail send
        message-circle messages-square rss radio cast compass""",
    "Media": """music headphones mic volume-2 video camera image film play pause
        list-music speaker podcast tv clapperboard""",
    "Productivity": """calendar clock timer notebook pen pencil clipboard-list
        list-checks check book-open bookmark briefcase calculator chart-bar table""",
    "System": """settings cpu monitor power hard-drive memory-stick battery bluetooth
        keyboard mouse printer usb lock key shield user users wrench refresh-cw
        sliders-horizontal""",
    "General": """star heart rocket gamepad-2 house zap sun moon coffee shopping-cart
        map-pin flag bell search palette lightbulb gift box car plane""",
}


def main():
    if len(sys.argv) > 1:
        data = Path(sys.argv[1]).read_bytes()
    else:
        with urlopen(URL, timeout=60) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Unexpected Lucide archive checksum")
    catalog = {}
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        def read(name):
            return archive.extractfile(f"lucide-{VERSION}/{name}").read()

        assets = {"LICENSE.txt": read("LICENSE")}
        for group, names in GROUPS.items():
            for name in names.split():
                tags = json.loads(read(f"icons/{name}.json"))["tags"]
                catalog[name] = [group, tags]
                assets[f"{name}.svg"] = read(f"icons/{name}.svg")
    DEST.mkdir(exist_ok=True)
    for filename, content in assets.items():
        (DEST / filename).write_bytes(content)
    (DEST / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
