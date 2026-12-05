"""First-pass Mojang mapping migration for Minecraft 1.21.11.
Only known name/package changes, not semantic API migrations.
Reference: https://docs.neoforged.net/primer/docs/1.21.11/
Run from repository root: python3 .github/scripts/migrate_12111.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "port" / "src"
TOKEN_MAP = {
    "ResourceLocation": "Identifier",
    "ResourceLocationException": "IdentifierException",
}
QUALIFIED_MAP = {
    "net.minecraft.Util": "net.minecraft.util.Util",
    "net.minecraft.BlockUtil": "net.minecraft.util.BlockUtil",
    "net.minecraft.FileUtil": "net.minecraft.util.FileUtil",
    "net.minecraft.advancements.critereon": "net.minecraft.advancements.criterion",
    "net.minecraft.client.renderer.RenderType": "net.minecraft.client.renderer.rendertype.RenderType",
}
changed = 0
for path in sorted(SRC.rglob("*")):
    if not path.is_file() or path.suffix not in {".java", ".accesswidener"}:
        continue
    raw = path.read_bytes()
    data = raw.decode("utf-8")
    migrated = data
    for old, new in QUALIFIED_MAP.items():
        migrated = re.sub(r"(?<![\w.])" + re.escape(old) + r"(?!\w)", new, migrated)
        migrated = migrated.replace(old.replace(".", "/"), new.replace(".", "/"))
    for old, new in TOKEN_MAP.items():
        migrated = re.sub(r"\b" + old + r"\b", new, migrated)
    if migrated != data:
        path.write_bytes(migrated.encode("utf-8"))
        changed += 1
print(f"Mapping migration: {changed} files changed")
