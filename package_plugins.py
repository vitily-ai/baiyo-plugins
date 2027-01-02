"""Build reproducible, host-specific plugin ZIPs and the standalone capture skill."""

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
PLUGIN = ROOT / "plugins/baiyo"
SKILL = "baiyo-capture/SKILL.md"


def archive(path, files):
    # Stored ZIPs with fixed metadata also reproduce across zlib versions.
    with ZipFile(path, "w") as output:
        for name, content in sorted(files.items()):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            output.writestr(info, content)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(destination):
    destination.mkdir(parents=True, exist_ok=True)
    skill = (PLUGIN / "skills" / SKILL).read_bytes()
    if not skill.startswith(b"---\nname: baiyo-capture\ndescription: "):
        raise ValueError("Missing baiyo-capture frontmatter")
    mcp = (PLUGIN / ".mcp.json").read_bytes()
    if json.loads(mcp) != {"mcpServers": {"baiyo": {
        "type": "http", "url": "https://mcp.baiyo.app/mcp"
    }}}:
        raise ValueError("Expected only the public Baiyo MCP endpoint")
    packages = {"baiyo-capture.zip": {SKILL: skill}}
    icon = (PLUGIN / "assets/icon.png").read_bytes()
    for host, manifest in (("claude", ".claude-plugin/plugin.json"),
                           ("openai", ".codex-plugin/plugin.json")):
        packages[f"baiyo-{host}.zip"] = {
            manifest: (PLUGIN / manifest).read_bytes(),
            "assets/icon.png": icon,
            ".mcp.json": mcp,
            f"skills/{SKILL}": skill,
        }
    checksums = [f"{archive(destination / name, files)}  {name}\n"
                 for name, files in packages.items()]
    (destination / "SHA256SUMS").write_text("".join(checksums), encoding="utf-8")


if __name__ == "__main__":
    build(ROOT / "dist")
