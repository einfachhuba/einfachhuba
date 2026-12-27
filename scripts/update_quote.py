"""Puts today's public letter from dailyletter.at into the letter cards and its text into README.md."""
import base64
import html
import io
import pathlib
import re
import urllib.request

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
ALT = re.compile(r'alt="Today\'s letter[^"]*"')
EMBEDDED = re.compile(r'href="data:image/webp;base64,[^"]*"')


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"Accept-Language": "en", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def clean(fragment: str) -> str:
    """HTML fragment to one line of plain text that is safe inside an HTML attribute."""
    text = html.unescape(re.sub(r"<[^>]+>", "", fragment))
    return html.escape(" ".join(text.split()))


def main() -> None:
    page = fetch("https://dailyletter.at/").decode("utf-8")
    # The source, if there is one, is a footer inside the blockquote.
    quote = re.search(r"<blockquote[^>]*>(.*?)(?:<footer[^>]*>(.*?)</footer>\s*)?</blockquote>", page, re.S)
    day = re.search(r'<time dateTime="(\d{4}-\d{2}-\d{2})"[^>]*>([^<]+)</time>', page, re.I)
    if not quote or not day or not clean(quote[1]):
        raise SystemExit("No quote found, nothing changed.")

    # The site's own share image, small enough to live inside the SVG.
    share = Image.open(io.BytesIO(fetch(f"https://dailyletter.at/api/image?day={day[1]}&lang=en&f=og")))
    buffer = io.BytesIO()
    share.convert("RGB").resize((960, 504), Image.LANCZOS).save(buffer, "webp", quality=88)
    href = f'href="data:image/webp;base64,{base64.b64encode(buffer.getvalue()).decode()}"'

    source = f" ({clean(quote[2])})" if quote[2] else ""
    alt = f'alt="Today\'s letter, {clean(day[2])}: {clean(quote[1])}{source}"'
    changes = {}
    for path, pattern, new in [(README, ALT, alt)] + [(p, EMBEDDED, href) for p in sorted(ROOT.glob("assets/letter-*.svg"))]:
        changes[path], count = pattern.subn(lambda _: new, path.read_text(encoding="utf-8"))
        if count != 1:
            raise SystemExit(f"Expected one place to update in {path.name}, found {count}.")
    for path, text in changes.items():
        path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
