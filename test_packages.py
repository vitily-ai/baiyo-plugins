import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from package_plugins import PLUGIN, ROOT, SKILL, build


class Packages(TestCase):
    def test_catalogs_resolve_the_same_plugin(self):
        for path in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
            catalog = json.loads((ROOT / path).read_bytes())
            entry, = catalog["plugins"]
            self.assertEqual(entry["name"], "baiyo")
            source = entry["source"]
            self.assertEqual(ROOT / (source if isinstance(source, str) else source["path"]), PLUGIN)

    def test_release_files(self):
        with TemporaryDirectory() as directory:
            out = Path(directory)
            build(out)
            skill = (PLUGIN / "skills" / SKILL).read_bytes()
            with ZipFile(out / "baiyo-capture.zip") as standalone:
                self.assertEqual(standalone.namelist(), [SKILL])
                self.assertEqual(standalone.read(SKILL), skill)
            versions = set()
            for host, folder in (("claude", ".claude-plugin"), ("openai", ".codex-plugin")):
                with ZipFile(out / f"baiyo-{host}.zip") as package:
                    manifest = f"{folder}/plugin.json"
                    self.assertCountEqual(package.namelist(), [manifest, ".mcp.json", f"skills/{SKILL}"])
                    self.assertEqual(package.read(f"skills/{SKILL}"), skill)
                    self.assertEqual(package.read(".mcp.json"), (PLUGIN / ".mcp.json").read_bytes())
                    data = json.loads(package.read(manifest))
                    self.assertEqual(data["name"], "baiyo")
                    versions.add(data["version"])
                    if host == "openai":
                        self.assertEqual(data["skills"], "./skills/")
                        self.assertEqual(data["mcpServers"], "./.mcp.json")
            self.assertEqual(len(versions), 1)
            checksums = (out / "SHA256SUMS").read_bytes()
            build(out)
            self.assertEqual((out / "SHA256SUMS").read_bytes(), checksums)
