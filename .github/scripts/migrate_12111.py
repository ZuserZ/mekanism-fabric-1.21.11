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
    "MobSpawnType": "EntitySpawnReason",
    "UseAnim": "ItemUseAnimation",
}
QUALIFIED_MAP = {
    "net.minecraft.world.entity.vehicle.Boat": "net.minecraft.world.entity.vehicle.boat.Boat",
    "net.minecraft.world.level.GameRules": "net.minecraft.world.level.gamerules.GameRules",
    "net.minecraft.client.renderer.FogRenderer": "net.minecraft.client.renderer.fog.FogRenderer",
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

# Compiler-confirmed NBT migrations from Build #3. Match exact line contents.
# Do not rewrite unrelated getters or bypass type checking.
NBT_FIXES = [
  {
    "file": "api/java/mekanism/api/chemical/IChemicalTank.java",
    "line": 361,
    "old": "if (nbt.contains(SerializationConstants.STORED, Tag.TAG_COMPOUND)) {",
    "new": "if ((nbt.get(SerializationConstants.STORED) instanceof net.minecraft.nbt.CompoundTag)) {"
  },
  {
    "file": "api/java/mekanism/api/chemical/IChemicalTank.java",
    "line": 362,
    "old": "setStackUnchecked(ChemicalStack.parseOptional(provider, nbt.getCompound(SerializationConstants.STORED)));",
    "new": "setStackUnchecked(ChemicalStack.parseOptional(provider, nbt.getCompoundOrEmpty(SerializationConstants.STORED)));"
  },
  {
    "file": "api/java/mekanism/api/fluid/IExtendedFluidTank.java",
    "line": 256,
    "old": "if (nbt.contains(SerializationConstants.STORED, Tag.TAG_COMPOUND)) {",
    "new": "if ((nbt.get(SerializationConstants.STORED) instanceof net.minecraft.nbt.CompoundTag)) {"
  },
  {
    "file": "api/java/mekanism/api/fluid/IExtendedFluidTank.java",
    "line": 257,
    "old": "setStackUnchecked(FluidStack.parseOptional(provider, nbt.getCompound(SerializationConstants.STORED)));",
    "new": "setStackUnchecked(FluidStack.parseOptional(provider, nbt.getCompoundOrEmpty(SerializationConstants.STORED)));"
  },
  {
    "file": "api/java/mekanism/api/Upgrade.java",
    "line": 90,
    "old": "if (nbtTags != null && nbtTags.contains(SerializationConstants.UPGRADES, Tag.TAG_LIST)) {",
    "new": "if (nbtTags != null && (nbtTags.get(SerializationConstants.UPGRADES) instanceof net.minecraft.nbt.ListTag)) {"
  },
  {
    "file": "api/java/mekanism/api/Upgrade.java",
    "line": 93,
    "old": "CompoundTag compound = list.getCompound(tagCount);",
    "new": "CompoundTag compound = list.getCompoundOrEmpty(tagCount);"
  },
  {
    "file": "api/java/mekanism/api/Upgrade.java",
    "line": 94,
    "old": "Upgrade upgrade = BY_ID.apply(compound.getInt(SerializationConstants.TYPE));",
    "new": "Upgrade upgrade = BY_ID.apply(compound.getInt(SerializationConstants.TYPE).orElse(0));"
  },
  {
    "file": "api/java/mekanism/api/DataHandlerUtils.java",
    "line": 22,
    "old": "CompoundTag tagCompound = storedContents.getCompound(tagCount);",
    "new": "CompoundTag tagCompound = storedContents.getCompoundOrEmpty(tagCount);"
  },
  {
    "file": "api/java/mekanism/api/DataHandlerUtils.java",
    "line": 23,
    "old": "byte id = tagCompound.getByte(key);",
    "new": "byte id = tagCompound.getByte(key).orElse((byte) 0);"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "line": 93,
    "old": "if (tag.contains(getTag(), Tag.TAG_LIST)) {",
    "new": "if ((tag.get(getTag()) instanceof net.minecraft.nbt.ListTag)) {"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "line": 115,
    "old": "if (tag.contains(getTag(), Tag.TAG_LIST)) {",
    "new": "if ((tag.get(getTag()) instanceof net.minecraft.nbt.ListTag)) {"
  },
  {
    "file": "main/java/mekanism/common/tile/base/TileEntityMekanism.java",
    "line": 992,
    "old": "radiationScale = tag.getFloat(SerializationConstants.RADIATION);",
    "new": "radiationScale = tag.getFloat(SerializationConstants.RADIATION).orElse(0F);"
  },
  {
    "file": "main/java/mekanism/common/lib/frequency/TileComponentFrequency.java",
    "line": 328,
    "old": "frequencyData.setFrequency(type.create(provider, frequencyNBT.getCompound(type.getName())));",
    "new": "frequencyData.setFrequency(type.create(provider, frequencyNBT.getCompoundOrEmpty(type.getName())));"
  },
  {
    "file": "main/java/mekanism/common/lib/frequency/TileComponentFrequency.java",
    "line": 361,
    "old": "if (hasCustomFrequencies() && data.contains(getComponentKey(), Tag.TAG_COMPOUND)) {",
    "new": "if (hasCustomFrequencies() && (data.get(getComponentKey()) instanceof net.minecraft.nbt.CompoundTag)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/frequency/TileComponentFrequency.java",
    "line": 363,
    "old": "CompoundTag frequencyNBT = data.getCompound(getComponentKey());",
    "new": "CompoundTag frequencyNBT = data.getCompoundOrEmpty(getComponentKey());"
  },
  {
    "file": "main/java/mekanism/common/lib/frequency/TileComponentFrequency.java",
    "line": 371,
    "old": "CompoundTag frequencyData = frequencyNBT.getCompound(type.getName());",
    "new": "CompoundTag frequencyData = frequencyNBT.getCompoundOrEmpty(type.getName());"
  }
]
nbt_changed = 0
for fix in NBT_FIXES:
    path = SRC / fix["file"]
    data = path.read_bytes().decode("utf-8")
    lines = data.splitlines(keepends=True)
    idx = fix["line"] - 1
    if idx >= len(lines) or lines[idx].strip() != fix["old"]:
        print(f"NBT migration skipped: {fix['file']}:{fix['line']} (source changed)")
        continue
    lines[idx] = lines[idx].replace(fix["old"], fix["new"], 1)
    path.write_bytes("".join(lines).encode("utf-8"))
    nbt_changed += 1
print(f"NBT migration: {nbt_changed} compiler-confirmed lines changed")
