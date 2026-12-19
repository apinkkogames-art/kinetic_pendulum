"""Documentation-only verifier and changed-file packager. Python standard library only.

Run from any directory: py -3 <this-file> --verify
--package writes only DELTA_MANIFEST.csv and the authorized handover ZIP.
No Android build, asset generation, network, Git mutation, or file deletion.
"""
from pathlib import Path, PurePosixPath
from html.parser import HTMLParser
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / "docs/reports/phase_00c_00"
MANIFEST = REPORT / "DELTA_MANIFEST.csv"
ARCHIVE = ROOT / "handover/phase_00c_00/PHASE_00C_00_DOCS_BOOTSTRAP_DELTA.zip"
SOURCE = ROOT / "docs/reference/design_pack_v1/docs"
HTML = ROOT / "design/authority/Kinetic_Music_Pendulum_PHASE_00A_R4_True_Black_Prototype.html"
DIRECTORIES = ["docs/authority", "docs/reference", "docs/reference/design_pack_v1/docs",
               "docs/drafts/v1_1", "docs/reports/phase_00c_00", "design/authority",
               "design/reference", "design/source", "design/export", "design/motion",
               "codex/prompts", "handover/phase_00c_00"]
REPORT_NAMES = ["01_PHASE_00C_00_BOOTSTRAP_REPORT.md", "02_CONFLICT_REGISTER.md",
                "03_DOC_CROSSWALK.md", "04_DOC_REQUIREMENT_TRACEABILITY.md",
                "05_DESIGN_ASSET_READINESS.md", "06_VALIDATION_RESULTS.md",
                "07_OWNER_UAT_CHECKLIST.md", "08_NEXT_PHASE_READINESS.md",
                "09_WORKSPACE_BASELINE.md"]
ALLOWED_MODIFICATIONS = {"README.md", "codex/prompts/PHASE_00C_00_DOCS_BOOTSTRAP.md"}
TEXT_SUFFIXES = {".md", ".html", ".json", ".csv", ".py"}
EXCLUDED_PARTS = {".git", ".gradle", ".idea", "build", "node_modules", "__pycache__"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def relative(path):
    return path.relative_to(ROOT).as_posix()


def safe_path(name):
    p = PurePosixPath(name)
    return bool(name) and "\\" not in name and not p.is_absolute() and ":" not in name and ".." not in p.parts and str(p) == name


def inventory():
    return {relative(p): {"sha256": sha(p.read_bytes()), "bytes": p.stat().st_size}
            for p in sorted(ROOT.rglob("*")) if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.package == args.verify:
        parser.error("choose exactly one of --package or --verify")
    checks = []

    def check(name, condition, detail):
        checks.append({"check": name, "result": "PASS" if condition else "FAIL", "actual": detail})
        if not condition:
            print(json.dumps({"verdict": "FAIL", "checks": checks}, indent=2, ensure_ascii=False))
            raise SystemExit(1)

    check("workspace", ROOT == Path("D:/PROJECT/KINETIC_PENDULUM"), str(ROOT))
    baseline = json.loads((REPORT / "BASELINE_INVENTORY.json").read_text(encoding="utf-8"))
    before = {r["path"]: {"sha256": r["sha256"], "bytes": r["bytes"]} for r in baseline["inventory"]}
    initial_manifest = json.loads((ROOT / "BOOTSTRAP_FILE_MANIFEST.json").read_text(encoding="utf-8"))
    check("initial_integrity", len(initial_manifest["files"]) == initial_manifest["count"] == 32
          and len(baseline["integrity"]) == 32
          and len({r["path"] for r in initial_manifest["files"]}) == 32
          and all(r["result"] == "PASS" and r["actual_sha256"] == r["expected_sha256"]
                  and r["actual_bytes"] == r["expected_bytes"] for r in baseline["integrity"])
          and all(before.get(r["path"]) == {"sha256": r["sha256"], "bytes": r["bytes"]} for r in initial_manifest["files"]),
          "32/32 original manifest entries match captured pre-edit hashes and sizes; no missing/mismatch")
    check("required_paths", all((ROOT / d).is_dir() for d in DIRECTORIES)
          and all((REPORT / n).is_file() for n in REPORT_NAMES)
          and all((ROOT / n).is_file() for n in before),
          "12 required directories, 9 numbered reports, all 33 baseline files present")
    current = inventory()
    changed = {p: ("MODIFY" if p in before else "ADD") for p in current if before.get(p) != current[p]}
    modifications = {p for p, action in changed.items() if action == "MODIFY"}
    check("baseline_preservation", modifications == ALLOWED_MODIFICATIONS and not set(before) - set(current),
          {"modified": sorted(modifications), "deleted": [], "unchanged_baseline": len(before) - len(modifications)})
    source_files = sorted(SOURCE.glob("*.md"))
    authority = sorted((ROOT / "docs/authority").glob("*.md"))
    design_authority = sorted((ROOT / "design/authority").glob("*"))
    check("source_authority_counts", len(source_files) == 13 and len(authority) == 6 and len(design_authority) == 3,
          {"original_docs": 13, "authority_docs": 6, "R4_candidates": 3})
    decoding_errors = []
    text_count = 0
    for name in current:
        if Path(name).suffix in TEXT_SUFFIXES:
            text_count += 1
            try:
                (ROOT / name).read_bytes().decode("utf-8-sig", errors="strict")
            except UnicodeDecodeError:
                decoding_errors.append(name)
    check("utf8_readability", not decoding_errors, {"text_files": text_count, "errors": decoding_errors})
    historical = ROOT / "docs/reference/design_pack_v1"
    pack_text = (historical / "PACK_SHA256.md").read_text(encoding="utf-8")
    pack_entries = re.findall(r"\| `([^`]+)` \| `([0-9a-f]{64})` \|", pack_text)
    missing_historical = []
    matched = 0
    for name, digest in pack_entries:
        p = historical / name
        if not p.is_file():
            missing_historical.append(name)
        else:
            check("historical_hash:" + name, sha(p.read_bytes()) == digest, "SHA-256 matches archived PACK_SHA256")
            matched += 1
    check("historic_pack_context", len(pack_entries) == 17 and matched == 15
          and set(missing_historical) == {"NEW_PROJECT_CHAT_START.md", "codex/PHASE_00_DESIGN_VALIDATION_PROMPT.md"},
          {"matched_present": matched, "historic_only_missing": missing_historical,
           "note": "Not declared bootstrap entries or mandatory source documents; documented archive limitation"})
    srd = (SOURCE / "03_SRD_PRODUCT_REQUIREMENTS.md").read_text(encoding="utf-8")
    trace = (REPORT / "04_DOC_REQUIREMENT_TRACEABILITY.md").read_text(encoding="utf-8")
    pattern = r"^\| ((?:FR-\d{3}|NFR-\d{2})) \|"
    original_ids = re.findall(pattern, srd, re.M)
    traced_ids = re.findall(pattern, trace, re.M)
    check("traceability_exact_ids", len(original_ids) == len(traced_ids) == 62
          and len(set(traced_ids)) == 62 and set(original_ids) == set(traced_ids),
          "34 P1 FR + 12 P2 FR + 16 NFR: 62/62 unique IDs; no invented/missing IDs")
    ux_source = (SOURCE / "06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md").read_text(encoding="utf-8")
    actual_ux = set(re.findall(r"UX-\d{2}", ux_source))
    check("traceability_screen_ids", set(re.findall(r"UX-\d{2}", trace)) <= actual_ux,
          "All explicitly referenced UX IDs exist in original UI specification")
    crosswalk = (REPORT / "03_DOC_CROSSWALK.md").read_text(encoding="utf-8")
    check("crosswalk_coverage", all(p.name in crosswalk for p in source_files), "13/13 original filenames mapped")
    broken_links = []
    link_count = 0
    for name in current:
        if not name.endswith(".md"):
            continue
        p = ROOT / name
        for target in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", p.read_text(encoding="utf-8")):
            target = target.strip("<>")
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                continue
            link_count += 1
            resolved = (p.parent / target.split("#")[0]).resolve()
            # On first packaging the manifest is created below, then required and verified.
            pending_manifest = args.package and resolved == MANIFEST.resolve()
            if not resolved.exists() and not pending_manifest:
                broken_links.append({"source": name, "target": target})
    check("markdown_local_links", not broken_links, {"links_checked": link_count, "broken": broken_links})
    ref_rows = list(csv.DictReader((REPORT / "REFERENCE_AUDIT.csv").open(encoding="utf-8", newline="")))
    check("relative_reference_classification", bool(ref_rows) and all(r["classification"] and r["reason"] for r in ref_rows),
          {"references_classified": len(ref_rows), "note": "Code spans, future paths and absent historic inputs distinguished from broken Markdown links"})
    html = HTML.read_text(encoding="utf-8")

    class Resources(HTMLParser):
        def __init__(self):
            super().__init__()
            self.refs = []

        def handle_starttag(self, tag, attrs):
            for key, val in attrs:
                if val and ((tag in {"script", "img", "iframe", "source"} and key == "src") or (tag == "link" and key == "href")):
                    self.refs.append(val)

    resources = Resources()
    resources.feed(html)
    static_refs = [r for r in resources.refs if not r.startswith("data:") and "${" not in r]
    urls = re.findall(r"url\([\"']?([^)'\"]+)", html)
    static_css = [r for r in urls if not r.startswith(("data:", "#"))]
    check("html_reference_shape", html.lower().startswith("<!doctype html>") and "</html>" in html
          and "<script>" in html and not static_refs and not static_css,
          {"static_external_or_file_assets": static_refs + static_css,
           "note": "Embedded/dynamic concept SVG only; no browser execution or computed-style assertion"})
    check("direct_root_alignment", "there is no staging folder" in (ROOT / "README.md").read_text(encoding="utf-8").lower()
          and "there is no staging folder" in (ROOT / "codex/prompts/PHASE_00C_00_DOCS_BOOTSTRAP.md").read_text(encoding="utf-8").lower()
          and not any((ROOT / p).exists() for p in ["_incoming", "staging"]),
          "Both edited bootstrap documents use direct-root workflow; no staging import folder created")
    forbidden = []
    for name in current:
        p = PurePosixPath(name)
        if any(part in EXCLUDED_PARTS for part in p.parts) or p.parts[0] == "app" or p.suffix.lower() in {".kt", ".java", ".apk", ".apks", ".aab", ".svg", ".webp", ".ogg", ".jks", ".keystore"} or p.name.lower().startswith(("gradle", "settings.gradle", "build.gradle")):
            forbidden.append(name)
    check("scope_guard", not forbidden and all(not any((ROOT / p).iterdir()) for p in ["design/source", "design/export", "design/motion"]),
          {"forbidden_files": forbidden, "asset_production_directories_empty": True, "Android_builds": "NOT RUN"})
    hash_groups = {}
    for name, info in current.items():
        if name != relative(ARCHIVE):
            hash_groups.setdefault(info["sha256"], []).append(name)
    duplicate_groups = [g for g in hash_groups.values() if len(g) > 1]
    check("duplicate_content", not duplicate_groups, {"identical_content_groups": duplicate_groups,
          "note": "Named pointer files link to single canonical reports; semantic disagreements reviewed in conflict register"})
    git = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, text=True, capture_output=True)
    check("git_state", git.returncode != 0 and not (ROOT / ".git").exists(),
          {"state": "NO_GIT_REPO", "command_exit": git.returncode, "stderr": git.stderr.strip(), "commit": "NOT RUN", "push": "NOT RUN"})
    # This CSV cannot include its own final SHA-256. The generated archive is also a container, not payload.
    payload = {p: action for p, action in changed.items() if p not in {relative(MANIFEST), relative(ARCHIVE)}}
    if args.package:
        with MANIFEST.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["path", "action", "sha256", "bytes", "reason"], lineterminator="\n")
            writer.writeheader()
            for name, action in sorted(payload.items()):
                reason = "Direct-root workflow and current phase delivery alignment" if action == "MODIFY" else "Phase 00C-00 documentation audit/report/proposal/validation evidence"
                writer.writerow({"path": name, "action": action, **current[name], "reason": reason})
        with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for name in sorted(set(payload) | {relative(MANIFEST)}):
                z.write(ROOT / name, name)
    check("delivery_files", MANIFEST.is_file() and ARCHIVE.is_file(), "DELTA manifest and ZIP exist")
    with MANIFEST.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        check("manifest_columns", reader.fieldnames == ["path", "action", "sha256", "bytes", "reason"], reader.fieldnames)
        rows = list(reader)
    check("manifest_inventory", len(rows) == len(payload) and {r["path"]: r["action"] for r in rows} == payload
          and len({r["path"] for r in rows}) == len(rows),
          {"payload_rows": len(rows), "ADD": sum(r["action"] == "ADD" for r in rows), "MODIFY": sum(r["action"] == "MODIFY" for r in rows), "DELETE": 0,
           "self_exclusions": [relative(MANIFEST), relative(ARCHIVE)]})
    for r in rows:
        check("manifest_hash:" + r["path"], safe_path(r["path"]) and r["action"] in {"ADD", "MODIFY"}
              and sha((ROOT / r["path"]).read_bytes()) == r["sha256"]
              and (ROOT / r["path"]).stat().st_size == int(r["bytes"]), "Disk payload hash/bytes/action/path verified")
    with zipfile.ZipFile(ARCHIVE) as z:
        names = z.namelist()
        check("zip_crc", z.testzip() is None, "All entries decompressed with matching CRC")
        check("zip_paths_membership", len(names) == len(set(names)) and all(safe_path(n) for n in names)
              and set(names) == set(payload) | {relative(MANIFEST)},
              {"entries": len(names), "relative_safe_unique": True, "only_changed_files_plus_manifest": True})
        check("zip_entry_hashes", all(z.read(n) == (ROOT / n).read_bytes() for n in names)
              and all(sha(z.read(r["path"])) == r["sha256"] for r in rows), "All ZIP entries equal disk; payload hashes match manifest")
    final_inventory = inventory()
    check("final_inventory", set(final_inventory) == set(before) | set(payload) | {relative(MANIFEST), relative(ARCHIVE)},
          {"baseline_files": len(before), "final_files": len(final_inventory), "added_including_manifest_and_zip": len(final_inventory) - len(before), "modified": len(modifications), "deleted": 0})
    print(json.dumps({"phase": "00C-00", "verdict": "PASS", "owner_uat": "PENDING_OWNER_UAT",
                      "checks": checks, "zip": {"path": str(ARCHIVE), "bytes": ARCHIVE.stat().st_size, "sha256": sha(ARCHIVE.read_bytes())}}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
