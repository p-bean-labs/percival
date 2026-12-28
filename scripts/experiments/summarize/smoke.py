"""Run the summarize extraction probes in the experimental container."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PDF_MARKER = "Percival synthetic PDF extraction fixture"
VIDEO = "https://www.youtube.com/watch?v=jNQXAC9IVRw"


def write_pdf(path: Path) -> None:
    stream = f"BT /F1 18 Tf 72 720 Td ({PDF_MARKER}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, content in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(b"%d 0 obj\n%s\nendobj\n" % (number, content))
    xref = len(pdf)
    pdf.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets:
        pdf.extend(b"%010d 00000 n \n" % offset)
    pdf.extend(b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % xref)
    path.write_bytes(pdf)


def extract(source: str, *flags: str) -> dict:
    result = subprocess.check_output(
        ["summarize", source, "--extract", "--no-cache", "--json", "--timeout", "25s", *flags],
        text=True,
        timeout=40,
    )
    payload = json.loads(result)
    assert payload["llm"] is None and payload["summary"] is None
    return payload["extracted"]


if __name__ == "__main__":
    assert os.geteuid() != 0 and os.statvfs("/app").f_flag & os.ST_RDONLY
    subprocess.run(["node", "--version"], check=True)
    subprocess.run(["summarize", "--version"], check=True)
    if sys.argv[1:] == ["--captions"]:
        captions = extract(VIDEO, "--youtube", "web")
        assert captions["transcriptSource"] in {"captionTracks", "youtubei"}
        assert captions["transcriptionProvider"] is None and captions["transcriptCharacters"] > 0
        print(f"Extracted {captions['transcriptCharacters']} characters via {captions['transcriptSource']}")
    else:
        with TemporaryDirectory(prefix="summarize-test-", dir="/tmp") as scratch:
            pdf = Path(scratch, "fixture.pdf")
            write_pdf(pdf)
            assert PDF_MARKER in extract(str(pdf))["content"]
        print("Extracted expected text from synthetic PDF")
