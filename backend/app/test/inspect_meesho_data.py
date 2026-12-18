
import json
from pathlib import Path
from bs4 import BeautifulSoup


HTML_FILE = Path("meesho_debug.html")


def inspect_structure(data, path="root", depth=0):

    indent = "  " * depth

    if isinstance(data, dict):

        print(f"{indent}{path} [DICT]")

        for key, value in data.items():
            if depth < 12:
                inspect_structure(
                    value,
                    f"{path}.{key}",
                    depth + 1
                )

    elif isinstance(data, list):

        print(f"{indent}{path} [LIST: {len(data)} items]")

        if data and depth < 12:
            inspect_structure(
                data[0],
                f"{path}[0]",
                depth + 1
            )

    else:

        value = repr(data)

        if len(value) > 150:
            value = value[:150] + "..."

        print(f"{indent}{path}: {value}")


def main():

    html = HTML_FILE.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")

    script = soup.find("script", id="__NEXT_DATA__")

    if not script:
        print("Next.js data not found.")
        return

    data = json.loads(script.string or script.get_text())

    print("\n========== NEXT.JS STRUCTURE ==========\n")

    inspect_structure(data)

    print("\n========== PROPS DATA ==========\n")

    props = data.get("props", {})

    print(json.dumps(
        props,
        indent=2,
        ensure_ascii=False,
        default=str
    )[:12000])


if __name__ == "__main__":
    main()
