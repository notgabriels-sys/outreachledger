from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

from .check import check_document
from .models import DECLARED_STATUS, OutreachDocument
from .render import render_brief, render_draft, render_send_checklist, render_targets_csv


class BuildError(ValueError):
    """A review packet could not be built safely."""


@dataclass(frozen=True)
class BuildResult:
    output_dir: Path
    files: tuple[Path, ...]


def build_packet(source: str | Path, output_dir: str | Path) -> BuildResult:
    """Validate a local document and atomically create a new review packet."""

    report = check_document(source)
    if not report.ok or report.document is None:
        raise BuildError("cannot build invalid outreach document:\n" + "\n".join(report.errors))

    output = Path(output_dir)
    if output.exists() or output.is_symlink():
        raise BuildError(f"output path already exists: {output}")
    if not output.name:
        raise BuildError("output path must name a directory")

    parent = output.parent
    parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=f".{output.name}.tmp-", dir=parent))
    try:
        generated = _write_packet(temporary, report.document)
        os.replace(temporary, output)
    except Exception:
        shutil.rmtree(temporary, ignore_errors=True)
        raise

    return BuildResult(output_dir=output, files=tuple(output / relative for relative in generated))


def _write_packet(root: Path, document: OutreachDocument) -> tuple[Path, ...]:
    drafts = root / "drafts"
    drafts.mkdir()

    generated: list[Path] = []
    _write_text(root / "OUTREACH_BRIEF.md", render_brief(document))
    generated.append(Path("OUTREACH_BRIEF.md"))
    _write_text(root / "SEND_CHECKLIST.md", render_send_checklist(document))
    generated.append(Path("SEND_CHECKLIST.md"))
    _write_text(root / "targets.csv", render_targets_csv(document))
    generated.append(Path("targets.csv"))

    for target in document.targets:
        draft_path = Path("drafts") / f"{target.id}.md"
        _write_text(root / draft_path, render_draft(document, target))
        generated.append(draft_path)

    manifest = {
        "format": "outreachledger-manifest/v1",
        "source_filename": document.source.name,
        "public_status": DECLARED_STATUS,
        "target_count": len(document.targets),
        "targets": [
            {
                "id": target.id,
                "organisation": target.organisation,
                "category": target.category,
                "approach": target.approach,
                "status": target.status,
                "research_checked_on": target.research_checked_on,
            }
            for target in document.targets
        ],
        "files": [
            _file_record(root / relative, relative)
            for relative in sorted(generated, key=lambda item: item.as_posix())
        ],
    }
    _write_text(root / "manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return tuple(generated + [Path("manifest.json")])


def _write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def _file_record(path: Path, relative: Path) -> dict[str, object]:
    payload = path.read_bytes()
    return {
        "path": relative.as_posix(),
        "byte_size": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }
