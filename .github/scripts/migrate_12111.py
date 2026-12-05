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

# Second pass: do not shift the line numbers used by the earlier NBT fixes.
# Names verified against the 1.21.1 and 1.21.11 Mojang mappings.
SECOND_MAP = {
    # Additional package moves verified against the 1.21.11 migration primer and mappings.
    "net.minecraft.client.model.ArmorStandModel": "net.minecraft.client.model.object.armorstand.ArmorStandModel",
    "net.minecraft.client.model.ArmorStandArmorModel": "net.minecraft.client.model.object.armorstand.ArmorStandArmorModel",
    "net.minecraft.client.model.PlayerModel": "net.minecraft.client.model.player.PlayerModel",
    "net.minecraft.client.model.ElytraModel": "net.minecraft.client.model.object.equipment.ElytraModel",
    "net.minecraft.client.model.ShieldModel": "net.minecraft.client.model.object.equipment.ShieldModel",
    "net.minecraft.client.model.PlayerCapeModel": "net.minecraft.client.model.player.PlayerCapeModel",
    "net.minecraft.client.model.PlayerEarsModel": "net.minecraft.client.model.player.PlayerEarsModel",
    "net.minecraft.world.item.ArmorMaterial": "net.minecraft.world.item.equipment.ArmorMaterial",
    "net.minecraft.world.entity.animal.Cow": "net.minecraft.world.entity.animal.cow.Cow",
    "net.minecraft.world.entity.animal.Fox": "net.minecraft.world.entity.animal.fox.Fox",
    "net.minecraft.core.component.DataComponentPredicate": "net.minecraft.core.component.DataComponentExactPredicate",
    "net.minecraft.world.level.portal.DimensionTransition": "net.minecraft.world.level.portal.TeleportTransition",
    "net.minecraft.client.resources.PlayerSkin": "net.minecraft.world.entity.player.PlayerSkin",
    "net.minecraft.world.level.storage.loot.parameters.LootContextParam": "net.minecraft.util.context.ContextKey",
    "net.minecraft.world.ItemInteractionResult": "net.minecraft.world.InteractionResult",
    "net.minecraft.util.FastColor.ARGB32": "net.minecraft.util.ARGB",
}
SECOND_TOKENS = {
    "DataComponentPredicate": "DataComponentExactPredicate",
    "DimensionTransition": "TeleportTransition",
    "PostDimensionTransition": "PostTeleportTransition",
    "LootContextParam": "ContextKey",
    "ItemInteractionResult": "InteractionResult",
}
second_changed = 0
for path in sorted(SRC.rglob("*.java")):
    data = path.read_bytes().decode("utf-8")
    migrated = data
    for old, new in SECOND_MAP.items():
        migrated = re.sub(r"(?<![\w.])" + re.escape(old) + r"(?!\w)", new, migrated)
    for old, new in SECOND_TOKENS.items():
        migrated = re.sub(r"\b" + old + r"\b", new, migrated)
    # The old annotations were removed by vanilla. This does not affect runtime.
    migrated = re.sub(r"(?m)^[ \t]*import net\.minecraft\.(?:MethodsReturnNonnullByDefault|FieldsAreNonnullByDefault);[ \t]*\r?\n", "", migrated)
    migrated = re.sub(r"@(?:MethodsReturnNonnullByDefault|FieldsAreNonnullByDefault)\b[ \t]*", "", migrated)
    if "import net.minecraft.util.FastColor;" in migrated:
        migrated = migrated.replace("import net.minecraft.util.FastColor;", "import net.minecraft.util.ARGB;")
    migrated = migrated.replace("FastColor.ARGB32.", "ARGB.")
    migrated = re.sub(r"\bARGB32\.", "ARGB.", migrated)
    migrated = migrated.replace("InteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION", "InteractionResult.TRY_WITH_EMPTY_HAND")
    migrated = migrated.replace("InteractionResult.SKIP_DEFAULT_BLOCK_INTERACTION", "InteractionResult.PASS")
    # Avoid duplicate imports after combining the two interaction result types.
    seen = set()
    out = []
    for line in migrated.splitlines(keepends=True):
        if line.startswith("import "):
            key = line.strip()
            if key in seen:
                continue
            seen.add(key)
        out.append(line)
    migrated = "".join(out)
    if migrated != data:
        path.write_bytes(migrated.encode("utf-8"))
        second_changed += 1
print(f"Second mapping migration: {second_changed} files changed")

# Build #5: class_9473 retained its intermediary identity but is now the
# general DataComponentGetter interface (BlockEntity.applyImplicitComponents).
# Preserve the existing supplier overload injection on that same identity.
for path in sorted(SRC.rglob("*.java")):
    data = path.read_bytes().decode("utf-8")
    migrated = data.replace("BlockEntity.DataComponentInput", "net.minecraft.core.component.DataComponentGetter")
    migrated = migrated.replace("import net.minecraft.world.level.block.entity.net.minecraft.core.component.DataComponentGetter;", "import net.minecraft.core.component.DataComponentGetter;")
    migrated = re.sub(r"\bDataComponentInput\b", "net.minecraft.core.component.DataComponentGetter", migrated)
    if migrated != data:
        path.write_bytes(migrated.encode("utf-8"))

# Third pass: only compiler-confirmed expressions, after the earlier mapping passes.
# Exact source-line matching avoids rewriting unrelated methods with the same name.
API_FIXES = [
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/DeferredHolder.java",
    "old": "return this.key.location();",
    "new": "return this.key.identifier();"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/DeferredHolder.java",
    "old": "return id.equals(this.key.location());",
    "new": "return id.equals(this.key.identifier());"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/common/extensions/IHolderExtension.java",
    "old": "return ((Holder<T>) this).unwrapKey().map(key -> key.location().toString()).orElse(\"[unregistered]\");",
    "new": "return ((Holder<T>) this).unwrapKey().map(key -> key.identifier().toString()).orElse(\"[unregistered]\");"
  },
  {
    "file": "api/java/mekanism/api/robit/RobitSkin.java",
    "old": "return Util.makeDescriptionId(\"robit_skin\", key.location());",
    "new": "return Util.makeDescriptionId(\"robit_skin\", key.identifier());"
  },
  {
    "file": "api/java/mekanism/api/Chunk3D.java",
    "old": "return \"[Chunk3D: \" + x + \", \" + z + \", dim=\" + dimension.location() + \"]\";",
    "new": "return \"[Chunk3D: \" + x + \", \" + z + \", dim=\" + dimension.identifier() + \"]\";"
  },
  {
    "file": "api/java/mekanism/api/chemical/ChemicalStack.java",
    "old": "return key == null ? MekanismAPI.CHEMICAL_REGISTRY.getDefaultKey() : key.location();",
    "new": "return key == null ? MekanismAPI.CHEMICAL_REGISTRY.getDefaultKey() : key.identifier();"
  },
  {
    "file": "api/java/mekanism/api/security/ITypedSecurityUtils.java",
    "old": "} else if (!player.level().isClientSide) {",
    "new": "} else if (!player.level().isClientSide()) {"
  },
  {
    "file": "api/java/mekanism/api/security/IBlockSecurityUtils.java",
    "old": "} else if (!level.isClientSide) {",
    "new": "} else if (!level.isClientSide()) {"
  },
  {
    "file": "api/java/mekanism/api/MekanismAPI.java",
    "old": "public static final Identifier EMPTY_CHEMICAL_NAME = EMPTY_CHEMICAL_KEY.location();",
    "new": "public static final Identifier EMPTY_CHEMICAL_NAME = EMPTY_CHEMICAL_KEY.identifier();"
  },
  {
    "file": "main/java/mekanism/common/content/gear/mekatool/ModuleFarmingUnit.java",
    "old": "} else if (world.isClientSide) {",
    "new": "} else if (world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/content/gear/mekatool/ModuleShearingUnit.java",
    "old": "return InteractionResult.sidedSuccess(level.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(level.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/content/gear/mekatool/ModuleShearingUnit.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/gear/ItemAtomicDisassembler.java",
    "old": "if (!world.isClientSide && entity instanceof ServerPlayer player && !player.isCreative() && getMode(stack) == DisassemblerMode.VEIN &&",
    "new": "if (!world.isClientSide() && entity instanceof ServerPlayer player && !player.isCreative() && getMode(stack) == DisassemblerMode.VEIN &&"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/DeferredRegister.java",
    "old": "return this.registryKey.location();",
    "new": "return this.registryKey.identifier();"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/DeferredRegister.java",
    "old": "return (Registry<T>) net.minecraft.core.registries.BuiltInRegistries.REGISTRY.get(this.registryKey.location());",
    "new": "return (Registry<T>) net.minecraft.core.registries.BuiltInRegistries.REGISTRY.get(this.registryKey.identifier());"
  },
  {
    "file": "main/java/mekanism/common/inventory/container/MekanismContainer.java",
    "old": "SelectedWindowData selectedWindow = player.level().isClientSide ? getSelectedWindow() : getSelectedWindow(player.getUUID());",
    "new": "SelectedWindowData selectedWindow = player.level().isClientSide() ? getSelectedWindow() : getSelectedWindow(player.getUUID());"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentSecurity.java",
    "old": "securityNBT.putUUID(SerializationConstants.OWNER_UUID, ownerUUID);",
    "new": "securityNBT.store(SerializationConstants.OWNER_UUID, net.minecraft.core.UUIDUtil.CODEC, ownerUUID);"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentSecurity.java",
    "old": "updateTag.putUUID(SerializationConstants.OWNER_UUID, ownerUUID);",
    "new": "updateTag.store(SerializationConstants.OWNER_UUID, net.minecraft.core.UUIDUtil.CODEC, ownerUUID);"
  },
  {
    "file": "main/java/mekanism/common/integration/computer/BaseComputerHelper.java",
    "old": "wrapped.put(SerializationConstants.DIMENSION, convert(globalPos.dimension().location()));",
    "new": "wrapped.put(SerializationConstants.DIMENSION, convert(globalPos.dimension().identifier()));"
  },
  {
    "file": "main/java/mekanism/common/lib/transmitter/DynamicNetwork.java",
    "old": "return world == null ? EffectiveSide.get().isClient() : world.isClientSide;",
    "new": "return world == null ? EffectiveSide.get().isClient() : world.isClientSide();"
  },
  {
    "file": "main/java/mekanism/common/lib/transmitter/DynamicNetwork.java",
    "old": "Mekanism.logger.warn(\"Removed transmitter at position: {} in {} was different than expected.\", pos, world == null ? null : world.dimension().location());",
    "new": "Mekanism.logger.warn(\"Removed transmitter at position: {} in {} was different than expected.\", pos, world == null ? null : world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/content/transporter/TransporterStack.java",
    "old": "progress = updateTag.getInt(SerializationConstants.PROGRESS);",
    "new": "progress = updateTag.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/content/transporter/TransporterStack.java",
    "old": "progress = nbtTags.getInt(SerializationConstants.PROGRESS);",
    "new": "progress = nbtTags.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/Transmitter.java",
    "old": "updateTag.putUUID(SerializationConstants.NETWORK, getTransmitterNetwork().getUUID());",
    "new": "updateTag.store(SerializationConstants.NETWORK, net.minecraft.core.UUIDUtil.CODEC, getTransmitterNetwork().getUUID());"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/Transmitter.java",
    "old": "redstoneReactive = nbtTags.getBoolean(SerializationConstants.REDSTONE);",
    "new": "redstoneReactive = nbtTags.getBoolean(SerializationConstants.REDSTONE).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/LogisticalTransporterBase.java",
    "old": "CompoundTag compound = tagList.getCompound(i);",
    "new": "CompoundTag compound = tagList.getCompoundOrEmpty(i);"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/LogisticalTransporterBase.java",
    "old": "addStack(compound.getInt(SerializationConstants.INDEX), stack);",
    "new": "addStack(compound.getInt(SerializationConstants.INDEX).orElse(0), stack);"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/LogisticalTransporterBase.java",
    "old": "addStack(nextId++, TransporterStack.readFromNBT(provider, tagList.getCompound(i)));",
    "new": "addStack(nextId++, TransporterStack.readFromNBT(provider, tagList.getCompoundOrEmpty(i)));"
  },
  {
    "file": "main/java/mekanism/common/lib/SidedBlockPos.java",
    "old": "pos = tag.getLong(SerializationConstants.POSITION);",
    "new": "pos = tag.getLong(SerializationConstants.POSITION).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/lib/SidedBlockPos.java",
    "old": "return new SidedBlockPos(pos, Direction.from3DDataValue(tag.getInt(SerializationConstants.SIDE)));",
    "new": "return new SidedBlockPos(pos, Direction.from3DDataValue(tag.getInt(SerializationConstants.SIDE).orElse(0)));"
  },
  {
    "file": "main/java/mekanism/common/lib/frequency/FrequencyManager.java",
    "old": "nbtTags.putUUID(SerializationConstants.OWNER_UUID, ownerUUID);",
    "new": "nbtTags.store(SerializationConstants.OWNER_UUID, net.minecraft.core.UUIDUtil.CODEC, ownerUUID);"
  },
  {
    "file": "main/java/mekanism/common/inventory/slot/BasicInventorySlot.java",
    "old": "setStackUnchecked(SerializerHelper.parseOversizedOptional(provider, nbt.getCompound(SerializationConstants.ITEM)));",
    "new": "setStackUnchecked(SerializerHelper.parseOversizedOptional(provider, nbt.getCompoundOrEmpty(SerializationConstants.ITEM)));"
  },
  {
    "file": "main/java/mekanism/common/util/MekanismUtils.java",
    "old": "if (reapply && !entity.level().isClientSide) {",
    "new": "if (reapply && !entity.level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/util/MekanismUtils.java",
    "old": "if (!entity.level().isClientSide) {",
    "new": "if (!entity.level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentChunkLoader.java",
    "old": "LOGGER.debug(\"Attempting to remove {} chunk tickets. Pos: {} World: {}\", tickets, pos, world.dimension().location());",
    "new": "LOGGER.debug(\"Attempting to remove {} chunk tickets. Pos: {} World: {}\", tickets, pos, world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentChunkLoader.java",
    "old": "LOGGER.debug(\"Attempting to add {} chunk tickets. Pos: {} World: {}\", tickets, prevPos, world.dimension().location());",
    "new": "LOGGER.debug(\"Attempting to add {} chunk tickets. Pos: {} World: {}\", tickets, prevPos, world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentChunkLoader.java",
    "old": "world.dimension().location());",
    "new": "world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentChunkLoader.java",
    "old": "Identifier worldName = world.dimension().location();",
    "new": "Identifier worldName = world.dimension().identifier();"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentEjector.java",
    "old": "strictInput = ejectorNBT.getBoolean(SerializationConstants.STRICT_INPUT);",
    "new": "strictInput = ejectorNBT.getBoolean(SerializationConstants.STRICT_INPUT).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/IValveHandler.java",
    "old": "CompoundTag valveNBT = valves.getCompound(i);",
    "new": "CompoundTag valveNBT = valves.getCompoundOrEmpty(i);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/IValveHandler.java",
    "old": "Direction side = Direction.from3DDataValue(valveNBT.getInt(SerializationConstants.SIDE));",
    "new": "Direction side = Direction.from3DDataValue(valveNBT.getInt(SerializationConstants.SIDE).orElse(0));"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockCache.java",
    "old": "int stored = tag.getInt(getStoredTagKey());",
    "new": "int stored = tag.getInt(getStoredTagKey()).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockData.java",
    "old": "tag.putUUID(SerializationConstants.INVENTORY_ID, inventoryID);",
    "new": "tag.store(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC, inventoryID);"
  },
  {
    "file": "main/java/mekanism/common/inventory/slot/FluidInventorySlot.java",
    "old": "isDraining = nbt.getBoolean(SerializationConstants.DRAINING);",
    "new": "isDraining = nbt.getBoolean(SerializationConstants.DRAINING).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/inventory/slot/FluidInventorySlot.java",
    "old": "isFilling = nbt.getBoolean(SerializationConstants.FILLING);",
    "new": "isFilling = nbt.getBoolean(SerializationConstants.FILLING).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityMultiblock.java",
    "old": "nbtTags.putUUID(SerializationConstants.INVENTORY_ID, cachedID);",
    "new": "nbtTags.store(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC, cachedID);"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityStructuralMultiblock.java",
    "old": "hasFormedMultiblock = tag.getBoolean(SerializationConstants.FORMED);",
    "new": "hasFormedMultiblock = tag.getBoolean(SerializationConstants.FORMED).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityStructuralMultiblock.java",
    "old": "canAccessGui = tag.getBoolean(SerializationConstants.GUI);",
    "new": "canAccessGui = tag.getBoolean(SerializationConstants.GUI).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockManager.java",
    "old": "CompoundTag cacheTags = cachesNbt.getCompound(i);",
    "new": "CompoundTag cacheTags = cachesNbt.getCompoundOrEmpty(i);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockManager.java",
    "old": "cacheTags.putUUID(SerializationConstants.INVENTORY_ID, entry.getKey());",
    "new": "cacheTags.store(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC, entry.getKey());"
  },
  {
    "file": "main/java/mekanism/common/inventory/slot/HybridInventorySlot.java",
    "old": "isDraining = nbt.getBoolean(SerializationConstants.DRAINING);",
    "new": "isDraining = nbt.getBoolean(SerializationConstants.DRAINING).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/inventory/slot/HybridInventorySlot.java",
    "old": "isFilling = nbt.getBoolean(SerializationConstants.FILLING);",
    "new": "isFilling = nbt.getBoolean(SerializationConstants.FILLING).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "lastReceivedEnergy = tag.getLong(SerializationConstants.ENERGY_USAGE);",
    "new": "lastReceivedEnergy = tag.getLong(SerializationConstants.ENERGY_USAGE).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "lastProcessed = tag.getDouble(SerializationConstants.LAST_PROCESSED);",
    "new": "lastProcessed = tag.getDouble(SerializationConstants.LAST_PROCESSED).orElse(0D);"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "CompoundTag tag = list.getCompound(i);",
    "new": "CompoundTag tag = list.getCompoundOrEmpty(i);"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "Direction side = Direction.from3DDataValue(tag.getInt(SerializationConstants.SIDE));",
    "new": "Direction side = Direction.from3DDataValue(tag.getInt(SerializationConstants.SIDE).orElse(0));"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "data.prevLevel = tag.getInt(SerializationConstants.LEVEL);",
    "new": "data.prevLevel = tag.getInt(SerializationConstants.LEVEL).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/lib/transmitter/DynamicBufferedNetwork.java",
    "old": "if (world != null && !world.isClientSide && world.getGameTime() != lastMarkDirtyTime) {",
    "new": "if (world != null && !world.isClientSide() && world.getGameTime() != lastMarkDirtyTime) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/MechanicalPipe.java",
    "old": "saveShare = FluidStack.parseOptional(provider, nbtTags.getCompound(SerializationConstants.FLUID));",
    "new": "saveShare = FluidStack.parseOptional(provider, nbtTags.getCompoundOrEmpty(SerializationConstants.FLUID));"
  },
  {
    "file": "main/java/mekanism/common/lib/math/Range3D.java",
    "old": "return \"[Range3D: \" + xMin + \", \" + zMin + \", \" + xMax + \", \" + zMax + \", dim=\" + dimension.location() + \"]\";",
    "new": "return \"[Range3D: \" + xMin + \", \" + zMin + \", \" + xMax + \", \" + zMax + \", dim=\" + dimension.identifier() + \"]\";"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/PressurizedTube.java",
    "old": "saveShare = ChemicalStack.parseOptional(provider, nbtTags.getCompound(SerializationConstants.BOXED_CHEMICAL));",
    "new": "saveShare = ChemicalStack.parseOptional(provider, nbtTags.getCompoundOrEmpty(SerializationConstants.BOXED_CHEMICAL));"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/PressurizedTube.java",
    "old": "network.setLastChemical(Chemical.parseOptionalHolder(provider, tag.getString(SerializationConstants.CHEMICAL)));",
    "new": "network.setLastChemical(Chemical.parseOptionalHolder(provider, tag.getString(SerializationConstants.CHEMICAL).orElse(\"\")));"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/UniversalCable.java",
    "old": "lastWrite = nbtTags.getLong(SerializationConstants.ENERGY);",
    "new": "lastWrite = nbtTags.getLong(SerializationConstants.ENERGY).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOCraftingWindow.java",
    "old": "if (world != null && !world.isClientSide) {",
    "new": "if (world != null && !world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "old": "loadAliases(nbt.getCompound(SerializationConstants.ALIASES));",
    "new": "loadAliases(nbt.getCompoundOrEmpty(SerializationConstants.ALIASES));"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "old": "aliases.putUUID(entry.getKey().toString(), entry.getValue());",
    "new": "aliases.store(entry.getKey().toString(), net.minecraft.core.UUIDUtil.CODEC, entry.getValue());"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setMinY(Mth.clamp(newMinY, level.getMinBuildHeight(), getMaxY()));",
    "new": "setMinY(Mth.clamp(newMinY, level.getMinY(), getMaxY()));"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setMaxY(Mth.clamp(newMaxY, getMinY(), level.getMaxBuildHeight() - 1));",
    "new": "setMaxY(Mth.clamp(newMaxY, getMinY(), level.getMaxY()));"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "Mekanism.logger.error(\"Filter failed or can't mine: {} @ {} {}\", state, getWorldNN().dimension().location(), pos);",
    "new": "Mekanism.logger.error(\"Filter failed or can't mine: {} @ {} {}\", state, getWorldNN().dimension().identifier(), pos);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "Mekanism.logger.error(\"State was air or was blacklisted (mismatch between search and runtime): {} @ {} {}\", state, getWorldNN().dimension().location(), pos);",
    "new": "Mekanism.logger.error(\"State was air or was blacklisted (mismatch between search and runtime): {} @ {} {}\", state, getWorldNN().dimension().identifier(), pos);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "Mekanism.logger.debug(\"Block was not loaded {} {}\", getWorldNN().dimension().location(), pos);",
    "new": "Mekanism.logger.debug(\"Block was not loaded {} {}\", getWorldNN().dimension().identifier(), pos);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "Mekanism.logger.debug(\"Denied mining block: {} @ {} {}\", state, level.dimension().location(), pos);",
    "new": "Mekanism.logger.debug(\"Denied mining block: {} @ {} {}\", state, level.dimension().identifier(), pos);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "running = nbt.getBoolean(SerializationConstants.RUNNING);",
    "new": "running = nbt.getBoolean(SerializationConstants.RUNNING).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "delay = nbt.getInt(SerializationConstants.DELAY);",
    "new": "delay = nbt.getInt(SerializationConstants.DELAY).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "numPowering = nbt.getInt(SerializationConstants.NUM_POWERING);",
    "new": "numPowering = nbt.getInt(SerializationConstants.NUM_POWERING).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setMinY(Math.max(newMinY, level.getMinBuildHeight()));",
    "new": "setMinY(Math.max(newMinY, level.getMinY()));"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setMaxY(Math.min(newMaxY, level.getMaxBuildHeight() - 1));",
    "new": "setMaxY(Math.min(newMaxY, level.getMaxY()));"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "int min = level.getMinBuildHeight();",
    "new": "int min = level.getMinY();"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "int max = level.getMaxBuildHeight() - 1;",
    "new": "int max = level.getMaxY();"
  },
  {
    "file": "main/java/mekanism/common/content/miner/MinerRegionCache.java",
    "old": "return this.level.getMinBuildHeight();",
    "new": "return this.level.getMinY();"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityInternalMultiblock.java",
    "old": "updateTag.putUUID(SerializationConstants.INVENTORY_ID, multiblockUUID);",
    "new": "updateTag.store(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC, multiblockUUID);"
  },
  {
    "file": "main/java/mekanism/common/block/attribute/AttributeHasBounding.java",
    "old": "Mekanism.logger.warn(\"Skipping removing block, expected bounding block but the block at {} in {} was {}\", p, level.dimension().location(),",
    "new": "Mekanism.logger.warn(\"Skipping removing block, expected bounding block but the block at {} in {} was {}\", p, level.dimension().identifier(),"
  },
  {
    "file": "main/java/mekanism/common/block/attribute/AttributeHasBounding.java",
    "old": "Mekanism.logger.warn(\"Unable to find Bounding Block Tile at: {} in {}\", boundingLocation, level.dimension().location());",
    "new": "Mekanism.logger.warn(\"Unable to find Bounding Block Tile at: {} in {}\", boundingLocation, level.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/block/attribute/AttributeHasBounding.java",
    "old": "Mekanism.logger.warn(\"Unable to set Bounding Block at: {} in {}\", boundingLocation, level.dimension().location());",
    "new": "Mekanism.logger.warn(\"Unable to set Bounding Block at: {} in {}\", boundingLocation, level.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/block/attribute/AttributeHasBounding.java",
    "old": "Mekanism.logger.warn(\"Unable to find Bounding Block Tile for sync at: {} in {}\", boundingLocation, level.dimension().location());",
    "new": "Mekanism.logger.warn(\"Unable to find Bounding Block Tile for sync at: {} in {}\", boundingLocation, level.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getInt(key));",
    "new": "setter.accept(nbt.getInt(key).orElse(0));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getLong(key));",
    "new": "setter.accept(nbt.getLong(key).orElse(0L));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getDouble(key));",
    "new": "setter.accept(nbt.getDouble(key).orElse(0D));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getString(key));",
    "new": "setter.accept(nbt.getString(key).orElse(\"\"));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getCompound(key));",
    "new": "setter.accept(nbt.getCompoundOrEmpty(key));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(FluidStack.parseOptional(provider, nbt.getCompound(key)));",
    "new": "setter.accept(FluidStack.parseOptional(provider, nbt.getCompoundOrEmpty(key)));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(ChemicalStack.parseOptional(provider, nbt.getCompound(key)));",
    "new": "setter.accept(ChemicalStack.parseOptional(provider, nbt.getCompoundOrEmpty(key)));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "String string = nbt.getString(key);",
    "new": "String string = nbt.getString(key).orElse(\"\");"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "Identifier value = Identifier.tryParse(nbt.getString(key));",
    "new": "Identifier value = Identifier.tryParse(nbt.getString(key).orElse(\"\"));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "return indexLookup.apply(nbt.getInt(key));",
    "new": "return indexLookup.apply(nbt.getInt(key).orElse(0));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(indexLookup.apply(nbt.getInt(key)));",
    "new": "setter.accept(indexLookup.apply(nbt.getInt(key).orElse(0)));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "Identifier rl = Identifier.tryParse(nbt.getString(key));",
    "new": "Identifier rl = Identifier.tryParse(nbt.getString(key).orElse(\"\"));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "nbt.putString(key, entry.location().toString());",
    "new": "nbt.putString(key, entry.identifier().toString());"
  },
  {
    "file": "main/java/mekanism/common/util/text/OwnerDisplay.java",
    "old": "} else if (player != null && !player.level().isClientSide || player == null && EffectiveSide.get().isServer()) {",
    "new": "} else if (player != null && !player.level().isClientSide() || player == null && EffectiveSide.get().isServer()) {"
  },
  {
    "file": "main/java/mekanism/common/util/WorldUtils.java",
    "old": "if (!(accessor instanceof Level level) || !level.isClientSide) {",
    "new": "if (!(accessor instanceof Level level) || !level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/util/RegistryUtils.java",
    "old": "Identifier name = Identifier.tryParse(nbt.getString(SerializationConstants.ID));",
    "new": "Identifier name = Identifier.tryParse(nbt.getString(SerializationConstants.ID).orElse(\"\"));"
  },
  {
    "file": "main/java/mekanism/common/util/RegistryUtils.java",
    "old": "return key.location();",
    "new": "return key.identifier();"
  },
  {
    "file": "main/java/mekanism/common/util/RegistryUtils.java",
    "old": "return key == null ? null : key.location();",
    "new": "return key == null ? null : key.identifier();"
  },
  {
    "file": "main/java/mekanism/common/util/InventoryUtils.java",
    "old": "if (!level.isClientSide && !stack.isEmpty()) {",
    "new": "if (!level.isClientSide() && !stack.isEmpty()) {"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/common/extensions/IBlockExtension.java",
    "old": "return level.setBlock(pos, fluid.createLegacyBlock(), level.isClientSide ? 11 : 3);",
    "new": "return level.setBlock(pos, fluid.createLegacyBlock(), level.isClientSide() ? 11 : 3);"
  },
  {
    "file": "main/java/mekanism/common/command/builders/BuildCommand.java",
    "old": ".filter(key -> key.location().getNamespace().startsWith(Mekanism.MODID))",
    "new": ".filter(key -> key.identifier().getNamespace().startsWith(Mekanism.MODID))"
  },
  {
    "file": "main/java/mekanism/common/attachments/BlockData.java",
    "old": "CompoundTag spawnData = blockEntityTag.getCompound(key);",
    "new": "CompoundTag spawnData = blockEntityTag.getCompoundOrEmpty(key);"
  },
  {
    "file": "main/java/mekanism/common/attachments/BlockData.java",
    "old": "RegistryUtils.getHolderById(spawnData.getCompound(SerializationConstants.ENTITY), BuiltInRegistries.ENTITY_TYPE)",
    "new": "RegistryUtils.getHolderById(spawnData.getCompoundOrEmpty(SerializationConstants.ENTITY), BuiltInRegistries.ENTITY_TYPE)"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/item/ComponentBackedInventorySlot.java",
    "old": "setStack(SerializerHelper.parseOversizedOptional(provider, nbt.getCompound(SerializationConstants.ITEM)));",
    "new": "setStack(SerializerHelper.parseOversizedOptional(provider, nbt.getCompoundOrEmpty(SerializationConstants.ITEM)));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/heat/ComponentBackedHeatCapacitor.java",
    "old": "capacity = nbt.getDouble(SerializationConstants.HEAT_CAPACITY);",
    "new": "capacity = nbt.getDouble(SerializationConstants.HEAT_CAPACITY).orElse(0D);"
  },
  {
    "file": "main/java/mekanism/common/registration/impl/MekanismDamageType.java",
    "old": "return key.location();",
    "new": "return key.identifier();"
  },
  {
    "file": "main/java/mekanism/common/registries/MekanismRobitSkins.java",
    "old": "return name.location();",
    "new": "return name.identifier();"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "if (level() != null && !level().isClientSide && getFollowing() && getOwner() != null) {",
    "new": "if (level() != null && !level().isClientSide() && getFollowing() && getOwner() != null) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "if (!level.isClientSide) {",
    "new": "if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "if (!level().isClientSide) {",
    "new": "if (!level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "} else if (!level().isClientSide) {",
    "new": "} else if (!level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "return InteractionResult.sidedSuccess(level().isClientSide);",
    "new": "return InteractionResult.sidedSuccess(level().isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "nbtTags.putUUID(SerializationConstants.OWNER_UUID, getOwnerUUID());",
    "new": "nbtTags.store(SerializationConstants.OWNER_UUID, net.minecraft.core.UUIDUtil.CODEC, getOwnerUUID());"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "setFollowing(nbtTags.getBoolean(SerializationConstants.FOLLOW));",
    "new": "setFollowing(nbtTags.getBoolean(SerializationConstants.FOLLOW).orElse(false));"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "setDropPickup(nbtTags.getBoolean(SerializationConstants.PICKUP_DROPS));",
    "new": "setDropPickup(nbtTags.getBoolean(SerializationConstants.PICKUP_DROPS).orElse(false));"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "progress = nbtTags.getInt(SerializationConstants.PROGRESS);",
    "new": "progress = nbtTags.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "if (level().isClientSide) {",
    "new": "if (level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "Mekanism.logger.error(\"Unknown Robit Skin: {}; resetting skin to base.\", skinKey.location());",
    "new": "Mekanism.logger.error(\"Unknown Robit Skin: {}; resetting skin to base.\", skinKey.identifier());"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "Mekanism.logger.error(\"Robit Skin: {}, has no textures; resetting skin to base.\", skinKey.location());",
    "new": "Mekanism.logger.error(\"Robit Skin: {}, has no textures; resetting skin to base.\", skinKey.identifier());"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/RegistryBuilder.java",
    "old": "this.defaultKey = key.location();",
    "new": "this.defaultKey = key.identifier();"
  },
  {
    "file": "main/java/mekanism/common/item/ItemPortableQIODashboard.java",
    "old": "if (!level.isClientSide && level.getGameTime() % (5 * SharedConstants.TICKS_PER_SECOND) == 0) {",
    "new": "if (!level.isClientSide() && level.getGameTime() % (5 * SharedConstants.TICKS_PER_SECOND) == 0) {"
  },
  {
    "file": "main/java/mekanism/common/inventory/container/item/PortableQIODashboardContainer.java",
    "old": "if (craftingWindowHolder instanceof PortableQIODashboardInventory inventory && inventory.getLevel() != null && inventory.getLevel().isClientSide) {",
    "new": "if (craftingWindowHolder instanceof PortableQIODashboardInventory inventory && inventory.getLevel() != null && inventory.getLevel().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/network/to_client/PacketUpdateTile.java",
    "old": "world.dimension().location());",
    "new": "world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/base/TagCache.java",
    "old": "if (!MekanismBlocks.BOUNDING_BLOCK.is(entry.getKey()) && WildcardMatcher.matches(name, entry.getKey().location().getNamespace())) {",
    "new": "if (!MekanismBlocks.BOUNDING_BLOCK.is(entry.getKey()) && WildcardMatcher.matches(name, entry.getKey().identifier().getNamespace())) {"
  },
  {
    "file": "main/java/mekanism/common/item/gear/ItemFlamethrower.java",
    "old": "if (!level.isClientSide) {",
    "new": "if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/gear/ItemMekaSuitArmor.java",
    "old": "if (!entity.level().isClientSide) {",
    "new": "if (!entity.level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/gear/ItemCanteen.java",
    "old": "if (!world.isClientSide && entityLiving instanceof Player player) {",
    "new": "if (!world.isClientSide() && entityLiving instanceof Player player) {"
  },
  {
    "file": "main/java/mekanism/common/item/gear/ItemMekaTool.java",
    "old": "if (!world.isClientSide && entity instanceof ServerPlayer player && !player.isCreative() &&",
    "new": "if (!world.isClientSide() && entity instanceof ServerPlayer player && !player.isCreative() &&"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "if (!player.level().isClientSide) {",
    "new": "if (!player.level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "return InteractionResult.sidedSuccess(player.level().isClientSide);",
    "new": "return InteractionResult.sidedSuccess(player.level().isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "if (!level.isClientSide) {",
    "new": "if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "return InteractionResultHolder.sidedSuccess(configCard, level.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(configCard, level.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "Identifier blockRegistryName = Identifier.tryParse(data.getString(SerializationConstants.DATA_TYPE));",
    "new": "Identifier blockRegistryName = Identifier.tryParse(data.getString(SerializationConstants.DATA_TYPE).orElse(\"\"));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemCraftingFormula.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemCraftingFormula.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurator.java",
    "old": "if (!world.isClientSide && player != null) {",
    "new": "if (!world.isClientSide() && player != null) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemGaugeDropper.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemGaugeDropper.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemAlloy.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemAlloy.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemTierInstaller.java",
    "old": "Mekanism.logger.warn(\"Got no upgrade data for block {} at position: {} in {} but it said it would be able to provide some.\", block, pos, world.dimension().location());",
    "new": "Mekanism.logger.warn(\"Got no upgrade data for block {} at position: {} in {} but it said it would be able to provide some.\", block, pos, world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemTierInstaller.java",
    "old": "Mekanism.logger.warn(\"Error upgrading block at position: {} in {}.\", pos, world.dimension().location());",
    "new": "Mekanism.logger.warn(\"Error upgrading block at position: {} in {}.\", pos, world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemTierInstaller.java",
    "old": "Mekanism.logger.warn(\"Error upgrading block at position: {} in {}. Expected a mekanism block as the result.\", pos, world.dimension().location());",
    "new": "Mekanism.logger.warn(\"Error upgrading block at position: {} in {}. Expected a mekanism block as the result.\", pos, world.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemRobit.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemRobit.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemRobit.java",
    "old": "if (!level.isClientSide && HolidayManager.hasRobitSkinsToday() && !stack.getOrDefault(MekanismDataComponents.DEFAULT_MANUALLY_SELECTED, false)) {",
    "new": "if (!level.isClientSide() && HolidayManager.hasRobitSkinsToday() && !stack.getOrDefault(MekanismDataComponents.DEFAULT_MANUALLY_SELECTED, false)) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDosimeter.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDosimeter.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDosimeter.java",
    "old": "if (!player.level().isClientSide) {",
    "new": "if (!player.level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDosimeter.java",
    "old": "return InteractionResult.sidedSuccess(player.level().isClientSide);",
    "new": "return InteractionResult.sidedSuccess(player.level().isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockQIOComponent.java",
    "old": "if (!level.isClientSide && level.getGameTime() % (5 * SharedConstants.TICKS_PER_SECOND) == 0) {",
    "new": "if (!level.isClientSide() && level.getGameTime() % (5 * SharedConstants.TICKS_PER_SECOND) == 0) {"
  },
  {
    "file": "main/java/mekanism/common/block/BlockMekanism.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/prefab/BlockBase.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/prefab/BlockTile.java",
    "old": "} else if (world.isClientSide) {",
    "new": "} else if (world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/prefab/BlockTile.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "old": "tag.putUUID(SerializationConstants.INVENTORY_ID, multiblockID);",
    "new": "tag.store(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC, multiblockID);"
  },
  {
    "file": "main/java/mekanism/common/block/interfaces/IHasTileEntity.java",
    "old": "return blockEntityType == type.get() ? (BlockEntityTicker<T>) type.getTicker(level.isClientSide) : null;",
    "new": "return blockEntityType == type.get() ? (BlockEntityTicker<T>) type.getTicker(level.isClientSide()) : null;"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockFluidTank.java",
    "old": "return InteractionResult.sidedSuccess(level.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(level.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockFluidTank.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockFluidTank.java",
    "old": "fluidState.getType(), pos, world.dimension().location(), fluid);",
    "new": "fluidState.getType(), pos, world.dimension().identifier(), fluid);"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockFluidTank.java",
    "old": "if (!level.isClientSide) {",
    "new": "if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/basic/BlockFluidTank.java",
    "old": "} else if (world.isClientSide) {",
    "new": "} else if (world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityFluidTank.java",
    "old": "CompoundTag fluidData = tag.getCompound(SerializationConstants.FLUID);",
    "new": "CompoundTag fluidData = tag.getCompoundOrEmpty(SerializationConstants.FLUID);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityFluidTank.java",
    "old": "String fluidId = fluidData.getString(SerializationConstants.ID);",
    "new": "String fluidId = fluidData.getString(SerializationConstants.ID).orElse(\"\");"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityFluidTank.java",
    "old": "int amount = fluidData.getInt(SerializationConstants.AMOUNT);",
    "new": "int amount = fluidData.getInt(SerializationConstants.AMOUNT).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityFluidTank.java",
    "old": "if (fluidData.getBoolean(SerializationConstants.VALVE)) {",
    "new": "if (fluidData.getBoolean(SerializationConstants.VALVE).orElse(false)) {"
  },
  {
    "file": "main/java/mekanism/common/item/block/ItemBlockPersonalStorage.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/block/ItemBlockPersonalStorage.java",
    "old": "if (!item.level().isClientSide) {",
    "new": "if (!item.level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/BlockPersonalStorage.java",
    "old": "if (!world.isClientSide && stack.getCount() == 1 && (!(placer instanceof Player player) || !player.getAbilities().instabuild)) {",
    "new": "if (!world.isClientSide() && stack.getCount() == 1 && (!(placer instanceof Player player) || !player.getAbilities().instabuild)) {"
  },
  {
    "file": "main/java/mekanism/common/block/basic/BlockBin.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/basic/BlockBin.java",
    "old": "return bin.toggleLock() ? InteractionResult.sidedSuccess(world.isClientSide) : InteractionResult.FAIL;",
    "new": "return bin.toggleLock() ? InteractionResult.sidedSuccess(world.isClientSide()) : InteractionResult.FAIL;"
  },
  {
    "file": "main/java/mekanism/common/block/basic/BlockBin.java",
    "old": "} else if (!world.isClientSide) {",
    "new": "} else if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/basic/BlockBin.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/block/BlockRadioactiveWasteBarrel.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/block/ItemBlockCardboardBox.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/BlockCardboardBox.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/BlockCardboardBox.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemGeigerCounter.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemUpgrade.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemUpgrade.java",
    "old": "return InteractionResult.sidedSuccess(world.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemSeismicReader.java",
    "old": "if (world.isClientSide) {",
    "new": "if (world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNutritionalPasteBucket.java",
    "old": "if (!level.isClientSide) {",
    "new": "if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "if (!world.isClientSide && player != null) {",
    "new": "if (!world.isClientSide() && player != null) {"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/RadiationSource.java",
    "old": "return new RadiationSource(blockPos.get(), nbt.getDouble(SerializationConstants.RADIATION));",
    "new": "return new RadiationSource(blockPos.get(), nbt.getDouble(SerializationConstants.RADIATION).orElse(0D));"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/MeltdownLevelData.java",
    "old": "Meltdown meltdown = Meltdown.load(meltdownList.getCompound(i));",
    "new": "Meltdown meltdown = Meltdown.load(meltdownList.getCompoundOrEmpty(i));"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/RadiationLevelData.java",
    "old": "RadiationSource src = RadiationSource.deserializeNBT(nbt.getCompound(i));",
    "new": "RadiationSource src = RadiationSource.deserializeNBT(nbt.getCompoundOrEmpty(i));"
  },
  {
    "file": "main/java/mekanism/common/lib/security/SecurityUtils.java",
    "old": "return isOp(player) || canAccess(player.getUUID(), securityProvider, ownerProvider, player.level().isClientSide);",
    "new": "return isOp(player) || canAccess(player.getUUID(), securityProvider, ownerProvider, player.level().isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/lib/security/SecurityUtils.java",
    "old": "return isOp(player) || canAccess(player.getUUID(), provider, securityProvider, ownerProvider, player.level().isClientSide);",
    "new": "return isOp(player) || canAccess(player.getUUID(), provider, securityProvider, ownerProvider, player.level().isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/lib/security/SecurityUtils.java",
    "old": "return isOp(player) || canAccessObject(player.getUUID(), security, player.level().isClientSide);",
    "new": "return isOp(player) || canAccessObject(player.getUUID(), security, player.level().isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/lib/security/ItemSecurityUtils.java",
    "old": "} else if (!level.isClientSide) {",
    "new": "} else if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/lib/security/ItemSecurityUtils.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/lib/security/ItemSecurityUtils.java",
    "old": "if (!level.isClientSide) {",
    "new": "if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/lib/inventory/personalstorage/PersonalStorageData.java",
    "old": "CompoundTag entry = entries.getCompound(i);",
    "new": "CompoundTag entry = entries.getCompoundOrEmpty(i);"
  },
  {
    "file": "main/java/mekanism/common/lib/inventory/personalstorage/PersonalStorageData.java",
    "old": "nbtEntry.putUUID(SerializationConstants.PERSONAL_STORAGE_ID, entry.getKey());",
    "new": "nbtEntry.store(SerializationConstants.PERSONAL_STORAGE_ID, net.minecraft.core.UUIDUtil.CODEC, entry.getKey());"
  },
  {
    "file": "main/java/mekanism/common/block/BlockQIOComponent.java",
    "old": "if (context.getLevel().isClientSide) {",
    "new": "if (context.getLevel().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/BlockBounding.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityBoundingBlock.java",
    "old": "level == null ? \"null\" : level.dimension().location());",
    "new": "level == null ? \"null\" : level.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityBoundingBlock.java",
    "old": "currentRedstoneLevel = nbt.getInt(SerializationConstants.REDSTONE);",
    "new": "currentRedstoneLevel = nbt.getInt(SerializationConstants.REDSTONE).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityBoundingBlock.java",
    "old": "currentRedstoneLevel = tag.getInt(SerializationConstants.REDSTONE);",
    "new": "currentRedstoneLevel = tag.getInt(SerializationConstants.REDSTONE).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/block/basic/BlockStructuralGlass.java",
    "old": "} else if (world.isClientSide) {",
    "new": "} else if (world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "setRoundRobinTarget(SidedBlockPos.deserialize(nbt.getCompound(SerializationConstants.ROUND_ROBIN_TARGET)));",
    "new": "setRoundRobinTarget(SidedBlockPos.deserialize(nbt.getCompoundOrEmpty(SerializationConstants.ROUND_ROBIN_TARGET)));"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "autoEject = dataMap.getBoolean(SerializationConstants.EJECT);",
    "new": "autoEject = dataMap.getBoolean(SerializationConstants.EJECT).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "roundRobin = dataMap.getBoolean(SerializationConstants.ROUND_ROBIN);",
    "new": "roundRobin = dataMap.getBoolean(SerializationConstants.ROUND_ROBIN).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "singleItem = dataMap.getBoolean(SerializationConstants.SINGLE_ITEM);",
    "new": "singleItem = dataMap.getBoolean(SerializationConstants.SINGLE_ITEM).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/block/prefab/BlockBasicMultiblock.java",
    "old": "} else if (world.isClientSide) {",
    "new": "} else if (world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityProgressMachine.java",
    "old": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS);",
    "new": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFuelwoodHeater.java",
    "old": "burnTime = nbt.getInt(SerializationConstants.BURN_TIME);",
    "new": "burnTime = nbt.getInt(SerializationConstants.BURN_TIME).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFuelwoodHeater.java",
    "old": "maxBurnTime = nbt.getInt(SerializationConstants.MAX_BURN_TIME);",
    "new": "maxBurnTime = nbt.getInt(SerializationConstants.MAX_BURN_TIME).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityChemicalDissolutionChamber.java",
    "old": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR);",
    "new": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityAdvancedElectricMachine.java",
    "old": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR);",
    "new": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityMetallurgicInfuser.java",
    "old": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR);",
    "new": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFormulaicAssemblicator.java",
    "old": "autoMode = nbt.getBoolean(SerializationConstants.AUTO);",
    "new": "autoMode = nbt.getBoolean(SerializationConstants.AUTO).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFormulaicAssemblicator.java",
    "old": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS);",
    "new": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFormulaicAssemblicator.java",
    "old": "pulseOperations = nbt.getInt(SerializationConstants.PULSE);",
    "new": "pulseOperations = nbt.getInt(SerializationConstants.PULSE).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFormulaicAssemblicator.java",
    "old": "stockControl = nbt.getBoolean(SerializationConstants.STOCK_CONTROL);",
    "new": "stockControl = nbt.getBoolean(SerializationConstants.STOCK_CONTROL).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityAntiprotonicNucleosynthesizer.java",
    "old": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR);",
    "new": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityPaintingMachine.java",
    "old": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR);",
    "new": "usedSoFar = nbt.getLong(SerializationConstants.USED_SO_FAR).orElse(0L);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFluidicPlenisher.java",
    "old": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS);",
    "new": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityFluidicPlenisher.java",
    "old": "finishedCalc = nbt.getBoolean(SerializationConstants.FINISHED);",
    "new": "finishedCalc = nbt.getBoolean(SerializationConstants.FINISHED).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityElectricPump.java",
    "old": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS);",
    "new": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntitySeismicVibrator.java",
    "old": "throw new ComputerException(\"Y '%d' is out of range must be between %d and %d. (Inclusive)\", y, level.getMinBuildHeight(), level.getMaxBuildHeight() - 1);",
    "new": "throw new ComputerException(\"Y '%d' is out of range must be between %d and %d. (Inclusive)\", y, level.getMinY(), level.getMaxY());"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntitySeismicVibrator.java",
    "old": "BlockPos minPos = getVerticalPos(chunkRelativeX, level.getMinBuildHeight(), chunkRelativeZ);",
    "new": "BlockPos minPos = getVerticalPos(chunkRelativeX, level.getMinY(), chunkRelativeZ);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityModificationStation.java",
    "old": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS);",
    "new": "operatingTicks = nbt.getInt(SerializationConstants.PROGRESS).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIOExporter.java",
    "old": "setRoundRobinTarget(SidedBlockPos.deserialize(nbt.getCompound(SerializationConstants.ROUND_ROBIN_TARGET)));",
    "new": "setRoundRobinTarget(SidedBlockPos.deserialize(nbt.getCompoundOrEmpty(SerializationConstants.ROUND_ROBIN_TARGET)));"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIOExporter.java",
    "old": "roundRobin = dataMap.getBoolean(SerializationConstants.ROUND_ROBIN);",
    "new": "roundRobin = dataMap.getBoolean(SerializationConstants.ROUND_ROBIN).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIOImporter.java",
    "old": "worldPosition.relative(getOppositeDirection()), level.dimension().location(), stack, ret);",
    "new": "worldPosition.relative(getOppositeDirection()), level.dimension().identifier(), stack, ret);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIORedstoneAdapter.java",
    "old": "boolean emitting = tag.getBoolean(SerializationConstants.EMITTING);",
    "new": "boolean emitting = tag.getBoolean(SerializationConstants.EMITTING).orElse(false);"
  },
  {
    "file": "main/java/mekanism/common/Mekanism.java",
    "old": "event.register(MekanismAPI.CHEMICAL_REGISTRY_NAME, MekanismAPI.EMPTY_CHEMICAL_KEY.location(), () -> MekanismAPI.EMPTY_CHEMICAL);",
    "new": "event.register(MekanismAPI.CHEMICAL_REGISTRY_NAME, MekanismAPI.EMPTY_CHEMICAL_KEY.identifier(), () -> MekanismAPI.EMPTY_CHEMICAL);"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "Identifier dimensionName = dimension.location();",
    "new": "Identifier dimensionName = dimension.identifier();"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "} else if (!event.getLevel().isClientSide && fallbackItemCollector != null && event.getEntity() instanceof ItemEntity entity && fallbackItemCollector.test(entity.getItem())) {",
    "new": "} else if (!event.getLevel().isClientSide() && fallbackItemCollector != null && event.getEntity() instanceof ItemEntity entity && fallbackItemCollector.test(entity.getItem())) {"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "chunkVersion = chunkVersions.getOrDefault(level.dimension().location(), Object2IntMaps.emptyMap())",
    "new": "chunkVersion = chunkVersions.getOrDefault(level.dimension().identifier(), Object2IntMaps.emptyMap())"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "int version = event.getData().getInt(SerializationConstants.WORLD_GEN_VERSION);",
    "new": "int version = event.getData().getInt(SerializationConstants.WORLD_GEN_VERSION).orElse(0);"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "chunkVersions.computeIfAbsent(dimension.location(), dim -> new Object2IntOpenHashMap<>())",
    "new": "chunkVersions.computeIfAbsent(dimension.identifier(), dim -> new Object2IntOpenHashMap<>())"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "Object2IntMap<ChunkPos> levelMap = chunkVersions.get(level.dimension().location());",
    "new": "Object2IntMap<ChunkPos> levelMap = chunkVersions.get(level.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "chunkVersions.remove(level.dimension().location());",
    "new": "chunkVersions.remove(level.dimension().identifier());"
  },
  {
    "file": "main/java/mekanism/common/CommonWorldTickHandler.java",
    "old": "Identifier dimensionName = world.dimension().location();",
    "new": "Identifier dimensionName = world.dimension().identifier();"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/NewRegistryEvent.java",
    "old": "if (!BuiltInRegistries.REGISTRY.containsKey(registry.key().location())) {",
    "new": "if (!BuiltInRegistries.REGISTRY.containsKey(registry.key().identifier())) {"
  },
  {
    "file": "main/java/mekanism/common/inventory/container/slot/VirtualCraftingOutputSlot.java",
    "old": "if (player.level().isClientSide || !(player instanceof ServerPlayer serverPlayer)) {",
    "new": "if (player.level().isClientSide() || !(player instanceof ServerPlayer serverPlayer)) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityFlame.java",
    "old": "if (!level().isClientSide && MekanismConfig.general.aestheticWorldDamage.get() && !hitFluid) {",
    "new": "if (!level().isClientSide() && MekanismConfig.general.aestheticWorldDamage.get() && !hitFluid) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityFlame.java",
    "old": "if (!level().isClientSide) {",
    "new": "if (!level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/integration/lookingat/jade/JadeTooltipRenderer.java",
    "old": "CompoundTag elementData = list.getCompound(i);",
    "new": "CompoundTag elementData = list.getCompoundOrEmpty(i);"
  },
  {
    "file": "main/java/mekanism/common/CommonPlayerTracker.java",
    "old": "if (!player.level().isClientSide) {",
    "new": "if (!player.level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/client/gui/machine/GuiDigitalMinerConfig.java",
    "old": "maxHeightLength = Math.max(Integer.toString(level.getMinBuildHeight()).length(), Integer.toString(level.getMaxBuildHeight() - 1).length());",
    "new": "maxHeightLength = Math.max(Integer.toString(level.getMinY()).length(), Integer.toString(level.getMaxBuildHeight() - 1).length());"
  },
  {
    "file": "main/java/mekanism/client/gui/item/GuiSeismicReader.java",
    "old": "this.minHeight = level.getMinBuildHeight();",
    "new": "this.minHeight = level.getMinY();"
  },
  {
    "file": "main/java/mekanism/client/render/tileentity/RenderDimensionalStabilizer.java",
    "old": "int minY = level.getMinBuildHeight();",
    "new": "int minY = level.getMinY();"
  },
  {
    "file": "main/java/mekanism/client/render/tileentity/RenderDimensionalStabilizer.java",
    "old": "level.getMinBuildHeight(),",
    "new": "level.getMinY(),"
  },
  {
    "file": "main/java/mekanism/client/ClientTickHandler.java",
    "old": "if (event.getLevel().isClientSide && event.getEntity() instanceof Player player && MekanismConfig.client.enablePlayerSounds.get()) {",
    "new": "if (event.getLevel().isClientSide() && event.getEntity() instanceof Player player && MekanismConfig.client.enablePlayerSounds.get()) {"
  },
  {
    "file": "main/java/mekanism/client/recipe_viewer/recipe/BoilerRecipeViewerRecipe.java",
    "old": "RecipeViewerUtils.synthetic(key.location(), \"boiler\", Mekanism.MODID),",
    "new": "RecipeViewerUtils.synthetic(key.identifier(), \"boiler\", Mekanism.MODID),"
  },
  {
    "file": "main/java/mekanism/client/recipe_viewer/alias/MekanismAliasMapping.java",
    "old": "return () -> Util.makeDescriptionId(\"enchantment\", enchantmentKey.location());",
    "new": "return () -> Util.makeDescriptionId(\"enchantment\", enchantmentKey.identifier());"
  },
  {
    "file": "main/java/mekanism/client/recipe_viewer/emi/ChemicalEmiStack.java",
    "old": "return key == null ? MekanismAPI.CHEMICAL_REGISTRY.getDefaultKey() : key.location();",
    "new": "return key == null ? MekanismAPI.CHEMICAL_REGISTRY.getDefaultKey() : key.identifier();"
  },
  {
    "file": "main/java/mekanism/client/recipe_viewer/RecipeViewerUtils.java",
    "old": "liquification.put(synthetic(entry.getKey().location(), \"liquification\", Mekanism.MODID), recipe);",
    "new": "liquification.put(synthetic(entry.getKey().identifier(), \"liquification\", Mekanism.MODID), recipe);"
  },
  {
    "file": "fabric/java/mekanism/fabric/datamaps/DataMapLoader.java",
    "old": "Identifier registry = type.registryKey().location();",
    "new": "Identifier registry = type.registryKey().identifier();"
  },
  {
    "file": "fabric/java/mekanism/fabric/datamaps/DataMapLoader.java",
    "old": "net.minecraft.core.registries.BuiltInRegistries.ITEM.getOptional(entry.getKey().location()).ifPresent(item -> {",
    "new": "net.minecraft.core.registries.BuiltInRegistries.ITEM.getOptional(entry.getKey().identifier()).ifPresent(item -> {"
  },
  {
    "file": "fabric/java/mekanism/fabric/datamaps/DataMapLoader.java",
    "old": "pair.putString(\"key\", value.getKey().location().toString());",
    "new": "pair.putString(\"key\", value.getKey().identifier().toString());"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/SmokeWorldDriver.java",
    "old": ".filter(e -> e.getKey().location().getNamespace().startsWith(\"mekanism\")).map(java.util.Map.Entry::getValue).toList();",
    "new": ".filter(e -> e.getKey().identifier().getNamespace().startsWith(\"mekanism\")).map(java.util.Map.Entry::getValue).toList();"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/SmokeWorldDriver.java",
    "old": "ServerLevel level = player.serverLevel();",
    "new": "ServerLevel level = player.level();"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/ScreenshotDriver.java",
    "old": "player.teleportTo(player.serverLevel(), x, y, z, yaw, pitch);",
    "new": "player.teleportTo(player.level(), x, y, z, yaw, pitch);"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/ScreenshotDriver.java",
    "old": "ServerLevel level = player.serverLevel();",
    "new": "ServerLevel level = player.level();"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/ScreenshotDriver.java",
    "old": "ServerLevel level = player(server).serverLevel();",
    "new": "ServerLevel level = player(server).level();"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/ScreenshotDriver.java",
    "old": "BuiltInRegistries.CREATIVE_MODE_TAB.entrySet().stream().filter(e -> e.getKey().location().equals(Mekanism.rl(\"mekanism\")))",
    "new": "BuiltInRegistries.CREATIVE_MODE_TAB.entrySet().stream().filter(e -> e.getKey().identifier().equals(Mekanism.rl(\"mekanism\")))"
  },
  {
    "file": "fabric/java/mekanism/fabric/compat/ConditionBridge.java",
    "old": "register(entry.getKey().location(), entry.getValue());",
    "new": "register(entry.getKey().identifier(), entry.getValue());"
  },
  {
    "file": "fabric/java/mekanism/fabric/bridge/ModBusLifecycle.java",
    "old": "if (!registry.key().location().getNamespace().equals(\"minecraft\") && !keys.contains(registry.key())) {",
    "new": "if (!registry.key().identifier().getNamespace().equals(\"minecraft\") && !keys.contains(registry.key())) {"
  },
  {
    "file": "fabric/java/mekanism/fabric/bridge/ModBusLifecycle.java",
    "old": "Registry<?> registry = BuiltInRegistries.REGISTRY.get(key.location());",
    "new": "Registry<?> registry = BuiltInRegistries.REGISTRY.get(key.identifier());"
  },
  {
    "file": "fabric/java/mekanism/fabric/bridge/ModBusLifecycle.java",
    "old": "entry.getValue().bind(entry.getKey().location());",
    "new": "entry.getValue().bind(entry.getKey().identifier());"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/common/extensions/ILevelExtension.java",
    "old": "return Component.literal(self().dimension().location().toString());",
    "new": "return Component.literal(self().dimension().identifier().toString());"
  },
  {
    "file": "fabric/java/mekanism/fabric/mixin/PlayerHooksMixin.java",
    "old": "if (self.level().isClientSide) {",
    "new": "if (self.level().isClientSide()) {"
  },
  {
    "file": "fabric/java/mekanism/fabric/mixin/PlayerHooksMixin.java",
    "old": "mekanism$attributeFlight = tag.getBoolean(GRANTED_FLIGHT_KEY);",
    "new": "mekanism$attributeFlight = tag.getBoolean(GRANTED_FLIGHT_KEY).orElse(false);"
  },
  {
    "file": "fabric/java/mekanism/fabric/mixin/MappedRegistryAliasMixin.java",
    "old": "Identifier alias = RegistryAliases.resolve(key(), key.location());",
    "new": "Identifier alias = RegistryAliases.resolve(key(), key.identifier());"
  },
  {
    "file": "fabric/java/mekanism/fabric/mixin/client/MenuTypeMixin.java",
    "old": "if (constructor instanceof IContainerFactory<T> factory && inventory.player.level().isClientSide) {",
    "new": "if (constructor instanceof IContainerFactory<T> factory && inventory.player.level().isClientSide()) {"
  },
  {
    "file": "fabric/java/mekanism/fabric/mixin/LivingEntityHooksMixin.java",
    "old": "if (!self.level().isClientSide && !self.isInvulnerableTo(source) && !self.isDeadOrDying()) {",
    "new": "if (!self.level().isClientSide() && !self.isInvulnerableTo(source) && !self.isDeadOrDying()) {"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/common/world/chunk/ForcedChunkStore.java",
    "old": "LOGGER.warn(\"Dropping forced chunks of unknown ticket controller {} in {}\", entry.getKey(), level.dimension().location());",
    "new": "LOGGER.warn(\"Dropping forced chunks of unknown ticket controller {} in {}\", entry.getKey(), level.dimension().identifier());"
  }
]
api_changed = 0
for fix in API_FIXES:
    path = SRC / fix["file"]
    lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    matching = [i for i, line in enumerate(lines) if line.strip() == fix["old"]]
    if len(matching) != 1:
        print(f"API fix skipped ({len(matching)} matches): {fix['file']} {fix['old']}")
        continue
    idx = matching[0]
    lines[idx] = lines[idx].replace(fix["old"], fix["new"], 1)
    path.write_bytes("".join(lines).encode("utf-8"))
    api_changed += 1
print(f"Third API migration: {api_changed} compiler-confirmed expressions changed")

# Fourth pass: typed NBT compatibility and remaining compiler-confirmed expressions.
LEGACY_FIXES = [
  {
    "file": "api/java/mekanism/api/Upgrade.java",
    "old": "ListTag list = nbtTags.getList(SerializationConstants.UPGRADES, Tag.TAG_COMPOUND);",
    "new": "ListTag list = mekanism.api.LegacyNbtAccess.list(nbtTags, SerializationConstants.UPGRADES, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, tile.getLegacyGasTanks(), tag.getList(SerializationConstants.GAS_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, tile.getLegacyGasTanks(), mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.GAS_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, tile.getLegacyInfuseTanks(), tag.getList(SerializationConstants.INFUSION_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, tile.getLegacyInfuseTanks(), mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.INFUSION_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, tile.getLegacyPigmentTanks(), tag.getList(SerializationConstants.PIGMENT_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, tile.getLegacyPigmentTanks(), mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.PIGMENT_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, tile.getLegacySlurryTanks(), tag.getList(SerializationConstants.SLURRY_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, tile.getLegacySlurryTanks(), mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.SLURRY_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, containers, tag.getList(SerializationConstants.GAS_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, containers, mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.GAS_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, containers, tag.getList(SerializationConstants.INFUSION_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, containers, mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.INFUSION_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, containers, tag.getList(SerializationConstants.PIGMENT_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, containers, mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.PIGMENT_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, containers, tag.getList(SerializationConstants.SLURRY_TANKS, Tag.TAG_COMPOUND));",
    "new": "read(provider, containers, mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.SLURRY_TANKS, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "read(provider, containers, tag.getList(containerTag, Tag.TAG_COMPOUND));",
    "new": "read(provider, containers, mekanism.api.LegacyNbtAccess.list(tag, containerTag, Tag.TAG_COMPOUND));"
  },
  {
    "file": "main/java/mekanism/common/content/transporter/TransporterStack.java",
    "old": "} else if (nbtTags.contains(SerializationConstants.ITEM, Tag.TAG_COMPOUND)) {//TODO - 1.22: Remove this legacy way of loading data",
    "new": "} else if (mekanism.api.LegacyNbtAccess.contains(nbtTags, SerializationConstants.ITEM, Tag.TAG_COMPOUND)) {//TODO - 1.22: Remove this legacy way of loading data"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/Transmitter.java",
    "old": "if (tag.hasUUID(SerializationConstants.NETWORK)) {",
    "new": "if (tag.read(SerializationConstants.NETWORK, net.minecraft.core.UUIDUtil.CODEC).isPresent()) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/Transmitter.java",
    "old": "UUID networkID = tag.getUUID(SerializationConstants.NETWORK);",
    "new": "UUID networkID = tag.read(SerializationConstants.NETWORK, net.minecraft.core.UUIDUtil.CODEC).orElseThrow();"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/Transmitter.java",
    "old": "if (tag.contains(SerializationConstants.CONNECTION, Tag.TAG_INT_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.CONNECTION, Tag.TAG_INT_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/LogisticalTransporterBase.java",
    "old": "if (tag.contains(SerializationConstants.ITEMS, Tag.TAG_LIST)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.ITEMS, Tag.TAG_LIST)) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/LogisticalTransporterBase.java",
    "old": "ListTag tagList = tag.getList(SerializationConstants.ITEMS, Tag.TAG_COMPOUND);",
    "new": "ListTag tagList = mekanism.api.LegacyNbtAccess.list(tag, SerializationConstants.ITEMS, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/LogisticalTransporterBase.java",
    "old": "if (nbtTags.contains(SerializationConstants.ITEMS, Tag.TAG_LIST)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbtTags, SerializationConstants.ITEMS, Tag.TAG_LIST)) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/LogisticalTransporterBase.java",
    "old": "ListTag tagList = nbtTags.getList(SerializationConstants.ITEMS, Tag.TAG_COMPOUND);",
    "new": "ListTag tagList = mekanism.api.LegacyNbtAccess.list(nbtTags, SerializationConstants.ITEMS, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/lib/SidedBlockPos.java",
    "old": "if (tag.contains(SerializationConstants.SIDE, Tag.TAG_INT)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.SIDE, Tag.TAG_INT)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/SidedBlockPos.java",
    "old": "if (tag.contains(SerializationConstants.POSITION, Tag.TAG_INT_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.POSITION, Tag.TAG_INT_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/SidedBlockPos.java",
    "old": "} else if (tag.contains(SerializationConstants.POSITION, Tag.TAG_LONG)) {",
    "new": "} else if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.POSITION, Tag.TAG_LONG)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/frequency/FrequencyManager.java",
    "old": "ListTag list = nbtTags.getList(SerializationConstants.FREQUENCY_LIST, Tag.TAG_COMPOUND);",
    "new": "ListTag list = mekanism.api.LegacyNbtAccess.list(nbtTags, SerializationConstants.FREQUENCY_LIST, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentEjector.java",
    "old": "if (ejectorNBT.contains(SerializationConstants.INPUT_COLOR, Tag.TAG_INT_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(ejectorNBT, SerializationConstants.INPUT_COLOR, Tag.TAG_INT_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentConfig.java",
    "old": "if (configNBT.contains(configKey, Tag.TAG_INT_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(configNBT, configKey, Tag.TAG_INT_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/IValveHandler.java",
    "old": "if (updateTag.contains(SerializationConstants.VALVE, Tag.TAG_LIST)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(updateTag, SerializationConstants.VALVE, Tag.TAG_LIST)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/IValveHandler.java",
    "old": "ListTag valves = updateTag.getList(SerializationConstants.VALVE, Tag.TAG_COMPOUND);",
    "new": "ListTag valves = mekanism.api.LegacyNbtAccess.list(updateTag, SerializationConstants.VALVE, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockManager.java",
    "old": "if (nbt.contains(SerializationConstants.CACHE, Tag.TAG_LIST)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.CACHE, Tag.TAG_LIST)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockManager.java",
    "old": "ListTag cachesNbt = nbt.getList(SerializationConstants.CACHE, Tag.TAG_COMPOUND);",
    "new": "ListTag cachesNbt = mekanism.api.LegacyNbtAccess.list(nbt, SerializationConstants.CACHE, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockManager.java",
    "old": "if (cacheTags.hasUUID(SerializationConstants.INVENTORY_ID)) {",
    "new": "if (cacheTags.read(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC).isPresent()) {"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockManager.java",
    "old": "UUID id = cacheTags.getUUID(SerializationConstants.INVENTORY_ID);",
    "new": "UUID id = cacheTags.read(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC).orElseThrow();"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "ListTag list = tags.getList(SerializationConstants.COILS, Tag.TAG_COMPOUND);",
    "new": "ListTag list = mekanism.api.LegacyNbtAccess.list(tags, SerializationConstants.COILS, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/PressurizedTube.java",
    "old": "if (nbtTags.contains(SerializationConstants.BOXED_CHEMICAL, Tag.TAG_COMPOUND)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbtTags, SerializationConstants.BOXED_CHEMICAL, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/PressurizedTube.java",
    "old": "if (tag.contains(SerializationConstants.CHEMICAL, Tag.TAG_STRING)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.CHEMICAL, Tag.TAG_STRING)) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/DiversionTransporter.java",
    "old": "if (tag.contains(SerializationConstants.MODE, Tag.TAG_INT_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.MODE, Tag.TAG_INT_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOCraftingWindow.java",
    "old": "if (world != null && !world.isClientSide) {",
    "new": "if (world != null && !world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "old": "boolean hasAliases = nbt.contains(SerializationConstants.ALIASES, Tag.TAG_COMPOUND);",
    "new": "boolean hasAliases = mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.ALIASES, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "old": "if (nbt.contains(SerializationConstants.ITEMS, Tag.TAG_COMPOUND)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.ITEMS, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "old": "UUID winningId = tag.getUUID(key);",
    "new": "UUID winningId = tag.read(key, net.minecraft.core.UUIDUtil.CODEC).orElseThrow();"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setMinY(Math.max(newMinY, level.getMinBuildHeight()));",
    "new": "setMinY(Math.max(newMinY, level.getMinY()));"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setMaxY(Math.min(newMaxY, level.getMaxBuildHeight() - 1));",
    "new": "setMaxY(Math.min(newMaxY, level.getMaxY()));"
  },
  {
    "file": "main/java/mekanism/common/tile/factory/TileEntityFactory.java",
    "old": "if (nbt.contains(SerializationConstants.PROGRESS, Tag.TAG_INT_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.PROGRESS, Tag.TAG_INT_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_INT_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_INT_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_BYTE)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_BYTE)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_SHORT)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_SHORT)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_INT)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_INT)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_LONG)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_LONG)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_FLOAT)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_FLOAT)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_DOUBLE)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_DOUBLE)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_BYTE_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_BYTE_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_STRING)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_STRING)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_LIST)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_LIST)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getList(key, type));",
    "new": "setter.accept(mekanism.api.LegacyNbtAccess.list(nbt, key, type));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_COMPOUND)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.contains(key, Tag.TAG_LONG_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_LONG_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "if (nbt.hasUUID(key)) {",
    "new": "if (nbt.read(key, net.minecraft.core.UUIDUtil.CODEC).isPresent()) {"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getUUID(key));",
    "new": "setter.accept(nbt.read(key, net.minecraft.core.UUIDUtil.CODEC).orElseThrow());"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "} else if (nbt.contains(key, Tag.TAG_STRING)) {",
    "new": "} else if (mekanism.api.LegacyNbtAccess.contains(nbt, key, Tag.TAG_STRING)) {"
  },
  {
    "file": "main/java/mekanism/common/util/RegistryUtils.java",
    "old": "if (nbt != null && nbt.contains(SerializationConstants.ID, Tag.TAG_STRING)) {",
    "new": "if (nbt != null && mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.ID, Tag.TAG_STRING)) {"
  },
  {
    "file": "main/java/mekanism/common/attachments/BlockData.java",
    "old": "if (spawnData.contains(SerializationConstants.ENTITY, Tag.TAG_COMPOUND)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(spawnData, SerializationConstants.ENTITY, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/heat/ComponentBackedHeatCapacitor.java",
    "old": "if (nbt.contains(SerializationConstants.HEAT_CAPACITY, Tag.TAG_DOUBLE)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.HEAT_CAPACITY, Tag.TAG_DOUBLE)) {"
  },
  {
    "file": "main/java/mekanism/common/attachments/containers/heat/ComponentBackedHeatCapacitor.java",
    "old": "if (nbt.contains(SerializationConstants.STORED, Tag.TAG_DOUBLE)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.STORED, Tag.TAG_DOUBLE)) {"
  },
  {
    "file": "main/java/mekanism/common/entity/EntityRobit.java",
    "old": "if (!level().isClientSide) {",
    "new": "if (!level().isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide);",
    "new": "return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "if (data == null || !data.contains(SerializationConstants.DATA_TYPE, Tag.TAG_STRING)) {",
    "new": "if (data == null || !mekanism.api.LegacyNbtAccess.contains(data, SerializationConstants.DATA_TYPE, Tag.TAG_STRING)) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "if (data == null || !data.contains(SerializationConstants.DATA_NAME, Tag.TAG_STRING)) {",
    "new": "if (data == null || !mekanism.api.LegacyNbtAccess.contains(data, SerializationConstants.DATA_NAME, Tag.TAG_STRING)) {"
  },
  {
    "file": "main/java/mekanism/common/item/ItemConfigurationCard.java",
    "old": "return data != null && data.contains(SerializationConstants.DATA_NAME, Tag.TAG_STRING);",
    "new": "return data != null && mekanism.api.LegacyNbtAccess.contains(data, SerializationConstants.DATA_NAME, Tag.TAG_STRING);"
  },
  {
    "file": "main/java/mekanism/common/block/BlockMekanism.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/block/prefab/BlockTile.java",
    "old": "} else if (world.isClientSide) {",
    "new": "} else if (world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "old": "tag.getUUID(SerializationConstants.INVENTORY_ID),",
    "new": "tag.read(SerializationConstants.INVENTORY_ID, net.minecraft.core.UUIDUtil.CODEC).orElseThrow(),"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockFluidTank.java",
    "old": "return InteractionResult.sidedSuccess(level.isClientSide);",
    "new": "return InteractionResult.sidedSuccess(level.isClientSide());"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockFluidTank.java",
    "old": "fluidState.getType(), pos, world.dimension().location(), fluid);",
    "new": "fluidState.getType(), pos, world.dimension().identifier(), fluid);"
  },
  {
    "file": "main/java/mekanism/common/item/block/machine/ItemBlockFluidTank.java",
    "old": "if (!level.isClientSide) {",
    "new": "if (!level.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityFluidTank.java",
    "old": "if (tag.contains(SerializationConstants.FLUID, Tag.TAG_COMPOUND)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(tag, SerializationConstants.FLUID, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "main/java/mekanism/common/lib/inventory/personalstorage/PersonalStorageData.java",
    "old": "ListTag entries = nbt.getList(SerializationConstants.DATA, Tag.TAG_COMPOUND);",
    "new": "ListTag entries = mekanism.api.LegacyNbtAccess.list(nbt, SerializationConstants.DATA, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/common/lib/inventory/personalstorage/PersonalStorageData.java",
    "old": "inventoriesById.put(entry.getUUID(SerializationConstants.PERSONAL_STORAGE_ID), inv);",
    "new": "inventoriesById.put(entry.read(SerializationConstants.PERSONAL_STORAGE_ID, net.minecraft.core.UUIDUtil.CODEC).orElseThrow(), inv);"
  },
  {
    "file": "main/java/mekanism/common/block/BlockBounding.java",
    "old": "if (!world.isClientSide) {",
    "new": "if (!world.isClientSide()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "if (nbt.contains(SerializationConstants.ROUND_ROBIN_TARGET, Tag.TAG_COMPOUND)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.ROUND_ROBIN_TARGET, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "main/java/mekanism/common/tile/factory/TileEntityItemStackChemicalToItemStackFactory.java",
    "old": "if (nbt.contains(SerializationConstants.USED_SO_FAR, Tag.TAG_LONG_ARRAY)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.USED_SO_FAR, Tag.TAG_LONG_ARRAY)) {"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIOExporter.java",
    "old": "if (nbt.contains(SerializationConstants.ROUND_ROBIN_TARGET, Tag.TAG_COMPOUND)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(nbt, SerializationConstants.ROUND_ROBIN_TARGET, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "main/java/mekanism/common/inventory/container/slot/VirtualCraftingOutputSlot.java",
    "old": "if (player.level().isClientSide || !(player instanceof ServerPlayer serverPlayer)) {",
    "new": "if (player.level().isClientSide() || !(player instanceof ServerPlayer serverPlayer)) {"
  },
  {
    "file": "main/java/mekanism/common/integration/lookingat/jade/JadeTooltipRenderer.java",
    "old": "if (data.contains(SerializationConstants.MEK_DATA, Tag.TAG_LIST)) {",
    "new": "if (mekanism.api.LegacyNbtAccess.contains(data, SerializationConstants.MEK_DATA, Tag.TAG_LIST)) {"
  },
  {
    "file": "main/java/mekanism/common/integration/lookingat/jade/JadeTooltipRenderer.java",
    "old": "ListTag list = data.getList(SerializationConstants.MEK_DATA, Tag.TAG_COMPOUND);",
    "new": "ListTag list = mekanism.api.LegacyNbtAccess.list(data, SerializationConstants.MEK_DATA, Tag.TAG_COMPOUND);"
  },
  {
    "file": "main/java/mekanism/client/gui/machine/GuiDigitalMinerConfig.java",
    "old": "maxHeightLength = Math.max(Integer.toString(level.getMinY()).length(), Integer.toString(level.getMaxBuildHeight() - 1).length());",
    "new": "maxHeightLength = Math.max(Integer.toString(level.getMinY()).length(), Integer.toString(level.getMaxY()).length());"
  },
  {
    "file": "fabric/java/mekanism/fabric/datamaps/DataMapLoader.java",
    "old": "for (Tag element : root.getList(typeId, Tag.TAG_COMPOUND)) {",
    "new": "for (Tag element : mekanism.api.LegacyNbtAccess.list(root, typeId, Tag.TAG_COMPOUND)) {"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/SmokeWorldDriver.java",
    "old": "ServerLevel level = player.serverLevel();",
    "new": "ServerLevel level = player.level();"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/ScreenshotDriver.java",
    "old": "ServerLevel level = player.serverLevel();",
    "new": "ServerLevel level = player.level();"
  },
  {
    "file": "fabric/java/mekanism/fabric/mixin/MappedRegistryAliasMixin.java",
    "old": "Identifier alias = RegistryAliases.resolve(key(), key.location());",
    "new": "Identifier alias = RegistryAliases.resolve(key(), key.identifier());"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/common/world/chunk/ForcedChunkStore.java",
    "old": "for (Tag element : tag.getList(controllerId, Tag.TAG_COMPOUND)) {",
    "new": "for (Tag element : mekanism.api.LegacyNbtAccess.list(tag, controllerId, Tag.TAG_COMPOUND)) {"
  }
]
legacy_changed = 0
for fix in LEGACY_FIXES:
    path = SRC / fix["file"]
    lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    for idx, line in enumerate(lines):
        if line.strip() == fix["old"]:
            lines[idx] = line.replace(fix["old"], fix["new"], 1)
            legacy_changed += 1
    path.write_bytes("".join(lines).encode("utf-8"))
print(f"Fourth API migration: {legacy_changed} compiler-confirmed lines changed")
helper = SRC / "api/java/mekanism/api/LegacyNbtAccess.java"
helper.write_text("package mekanism.api;\n\nimport net.minecraft.nbt.CompoundTag;\nimport net.minecraft.nbt.ListTag;\nimport net.minecraft.nbt.Tag;\n\n/** Compatibility for the legacy typed NBT reads. */\npublic final class LegacyNbtAccess {\n    private LegacyNbtAccess() {}\n    public static boolean contains(CompoundTag tag, String key, int type) {\n        Tag value = tag.get(key);\n        if (value == null) return false;\n        int id = value.getId();\n        return type == 99 ? id >= 1 && id <= 6 : id == type;\n    }\n    public static ListTag list(CompoundTag tag, String key, int type) {\n        ListTag list = tag.getListOrEmpty(key);\n        for (Tag element : list) {\n            if (element.getId() != type) return new ListTag();\n        }\n        return list;\n    }\n}\n", encoding="utf-8")

# Fifth pass: migrate the pre-1.21.2 interaction result wrappers.
# Preserve returned stacks on successful interactions and client/server swing behavior.
interaction_changed = 0
for path in sorted(SRC.rglob("*.java")):
    data = path.read_bytes().decode("utf-8")
    migrated = data
    if "import net.minecraft.world.InteractionResultHolder;" in migrated:
        if "import net.minecraft.world.InteractionResult;" in migrated:
            migrated = migrated.replace("import net.minecraft.world.InteractionResultHolder;\n", "")
        else:
            migrated = migrated.replace("import net.minecraft.world.InteractionResultHolder;", "import net.minecraft.world.InteractionResult;")
        migrated = re.sub(r"\bInteractionResultHolder<ItemStack>", "InteractionResult", migrated)
        migrated = re.sub(r"\bInteractionResultHolder\.(success|consume)\((\w+)\)", lambda m: "InteractionResult." + m[1].upper() + ".heldItemTransformedTo(" + m[2] + ")", migrated)
        migrated = re.sub(r"\bInteractionResultHolder\.(pass|fail)\((\w+)\)", lambda m: "InteractionResult." + m[1].upper(), migrated)
        migrated = re.sub(r"\bInteractionResultHolder\.sidedSuccess\((\w+),\s*([^;\n]+)\)(?=;)", r"(\2 ? InteractionResult.SUCCESS : InteractionResult.CONSUME).heldItemTransformedTo(\1)", migrated)
    migrated = re.sub(r"\bInteractionResult\.sidedSuccess\(([^;\n]+)\)(?=;)", r"(\1 ? InteractionResult.SUCCESS : InteractionResult.CONSUME)", migrated)
    # Screen.hasShiftDown was moved to the Minecraft singleton.
    migrated = migrated.replace("Screen.hasShiftDown()", "net.minecraft.client.Minecraft.getInstance().hasShiftDown()")
    # Fix direct directional property declarations; vanilla uses EnumProperty<Direction>.
    if "import net.minecraft.world.level.block.state.properties.DirectionProperty;" in migrated:
        if "import net.minecraft.world.level.block.state.properties.EnumProperty;" in migrated:
            migrated = migrated.replace("import net.minecraft.world.level.block.state.properties.DirectionProperty;\n", "")
        else:
            migrated = migrated.replace("import net.minecraft.world.level.block.state.properties.DirectionProperty;", "import net.minecraft.world.level.block.state.properties.EnumProperty;")
        migrated = re.sub(r"\bDirectionProperty\b(?!\s*\.)", "EnumProperty<Direction>", migrated)
        migrated = migrated.replace("DirectionProperty.create(", "EnumProperty.create(")
    if migrated != data:
        path.write_bytes(migrated.encode("utf-8"))
        interaction_changed += 1
print(f"Interaction migration: {interaction_changed} files changed")

# Sixth pass: exact, compiler-confirmed call-site migrations from build 9.
MESSAGE_AND_POS_FIXES = [
  {
    "file": "main/java/mekanism/common/content/gear/mekatool/ModuleVeinMiningUnit.java",
    "old": "player.sendSystemMessage(MekanismUtils.logFormat(MekanismLang.MODULE_MODE_CHANGE.translate(MekanismLang.MODULE_EXTENDED_MODE, EnumColor.INDIGO, !extended)));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismUtils.logFormat(MekanismLang.MODULE_MODE_CHANGE.translate(MekanismLang.MODULE_EXTENDED_MODE, EnumColor.INDIGO, !extended)));"
  },
  {
    "file": "main/java/mekanism/common/lib/SidedBlockPos.java",
    "old": "pos = NbtUtils.readBlockPos(tag, SerializationConstants.POSITION).map(BlockPos::asLong).orElse(Long.MAX_VALUE);",
    "new": "pos = mekanism.api.LegacyNbtAccess.readBlockPos(tag, SerializationConstants.POSITION).map(BlockPos::asLong).orElse(Long.MAX_VALUE);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/IValveHandler.java",
    "old": "valveNBT.put(SerializationConstants.POSITION, NbtUtils.writeBlockPos(valveData.location));",
    "new": "valveNBT.put(SerializationConstants.POSITION, mekanism.api.LegacyNbtAccess.writeBlockPos(valveData.location));"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockData.java",
    "old": "Optional<BlockPos> minPos = NbtUtils.readBlockPos(tag, SerializationConstants.MIN);",
    "new": "Optional<BlockPos> minPos = mekanism.api.LegacyNbtAccess.readBlockPos(tag, SerializationConstants.MIN);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockData.java",
    "old": "Optional<BlockPos> maxPos = NbtUtils.readBlockPos(tag, SerializationConstants.MAX);",
    "new": "Optional<BlockPos> maxPos = mekanism.api.LegacyNbtAccess.readBlockPos(tag, SerializationConstants.MAX);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockData.java",
    "old": "tag.put(SerializationConstants.RENDER_LOCATION, NbtUtils.writeBlockPos(renderLocation));",
    "new": "tag.put(SerializationConstants.RENDER_LOCATION, mekanism.api.LegacyNbtAccess.writeBlockPos(renderLocation));"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockData.java",
    "old": "tag.put(SerializationConstants.MIN, NbtUtils.writeBlockPos(bounds.getMinPos()));",
    "new": "tag.put(SerializationConstants.MIN, mekanism.api.LegacyNbtAccess.writeBlockPos(bounds.getMinPos()));"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockData.java",
    "old": "tag.put(SerializationConstants.MAX, NbtUtils.writeBlockPos(bounds.getMaxPos()));",
    "new": "tag.put(SerializationConstants.MAX, mekanism.api.LegacyNbtAccess.writeBlockPos(bounds.getMaxPos()));"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityMultiblock.java",
    "old": "player.sendSystemMessage(result.getResultText());",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, result.getResultText());"
  },
  {
    "file": "main/java/mekanism/common/tile/prefab/TileEntityStructuralMultiblock.java",
    "old": "player.sendSystemMessage(result.getResultText());",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, result.getResultText());"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "tag.put(SerializationConstants.POSITION, NbtUtils.writeBlockPos(data.coilPos));",
    "new": "tag.put(SerializationConstants.POSITION, mekanism.api.LegacyNbtAccess.writeBlockPos(data.coilPos));"
  },
  {
    "file": "main/java/mekanism/common/content/sps/SPSMultiblockData.java",
    "old": "Optional<BlockPos> pos = NbtUtils.readBlockPos(tag, SerializationConstants.POSITION);",
    "new": "Optional<BlockPos> pos = mekanism.api.LegacyNbtAccess.readBlockPos(tag, SerializationConstants.POSITION);"
  },
  {
    "file": "main/java/mekanism/common/content/boiler/BoilerMultiblockData.java",
    "old": "tag.put(SerializationConstants.RENDER_Y, NbtUtils.writeBlockPos(upperRenderLocation));",
    "new": "tag.put(SerializationConstants.RENDER_Y, mekanism.api.LegacyNbtAccess.writeBlockPos(upperRenderLocation));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "NbtUtils.readBlockPos(nbt, key).ifPresent(setter);",
    "new": "mekanism.api.LegacyNbtAccess.readBlockPos(nbt, key).ifPresent(setter);"
  },
  {
    "file": "main/java/mekanism/common/command/ChunkCommand.java",
    "old": "player.sendSystemMessage(message);",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, message);"
  },
  {
    "file": "main/java/mekanism/common/base/MekFakePlayer.java",
    "old": "if (actual != null && actual.serverLevel() == world) {",
    "new": "if (actual != null && actual.level() == world) {"
  },
  {
    "file": "main/java/mekanism/common/base/holiday/Holiday.java",
    "old": "player.sendSystemMessage(MekanismLang.HOLIDAY_BORDER.translate(message.themedLines(), EnumColor.DARK_BLUE,",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.HOLIDAY_BORDER.translate(message.themedLines(), EnumColor.DARK_BLUE,"
  },
  {
    "file": "main/java/mekanism/common/base/holiday/Holiday.java",
    "old": "player.sendSystemMessage(line);",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, line);"
  },
  {
    "file": "main/java/mekanism/common/base/holiday/Holiday.java",
    "old": "player.sendSystemMessage(MekanismLang.HOLIDAY_BORDER.translate(message.themedLines(), EnumColor.DARK_BLUE, \"[=======]\"));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.HOLIDAY_BORDER.translate(message.themedLines(), EnumColor.DARK_BLUE, \"[=======]\"));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "player.sendSystemMessage(MekanismUtils.logFormat(MekanismLang.DICTIONARY_NO_KEY));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismUtils.logFormat(MekanismLang.DICTIONARY_NO_KEY));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "player.sendSystemMessage(MekanismUtils.logFormat(tagsFoundEntry));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismUtils.logFormat(tagsFoundEntry));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDictionary.java",
    "old": "player.sendSystemMessage(MekanismLang.DICTIONARY_KEY.translateColored(EnumColor.DARK_GREEN, tag));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.DICTIONARY_KEY.translateColored(EnumColor.DARK_GREEN, tag));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDosimeter.java",
    "old": "player.sendSystemMessage(doseLangEntry.translateColored(EnumColor.GRAY, severityColor, UnitDisplayUtils.getDisplayShort(radiation, RadiationUnit.SV, 3)));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, doseLangEntry.translateColored(EnumColor.GRAY, severityColor, UnitDisplayUtils.getDisplayShort(radiation, RadiationUnit.SV, 3)));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemDosimeter.java",
    "old": "player.sendSystemMessage(MekanismLang.RADIATION_DECAY_TIME.translateColored(EnumColor.GRAY, severityColor,",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.RADIATION_DECAY_TIME.translateColored(EnumColor.GRAY, severityColor,"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "old": "Optional<BlockPos> minPos = NbtUtils.readBlockPos(tag, SerializationConstants.MIN);",
    "new": "Optional<BlockPos> minPos = mekanism.api.LegacyNbtAccess.readBlockPos(tag, SerializationConstants.MIN);"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "old": "Optional<BlockPos> maxPos = NbtUtils.readBlockPos(tag, SerializationConstants.MAX);",
    "new": "Optional<BlockPos> maxPos = mekanism.api.LegacyNbtAccess.readBlockPos(tag, SerializationConstants.MAX);"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "old": "tag.put(SerializationConstants.MIN, NbtUtils.writeBlockPos(minPos));",
    "new": "tag.put(SerializationConstants.MIN, mekanism.api.LegacyNbtAccess.writeBlockPos(minPos));"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "old": "tag.put(SerializationConstants.MAX, NbtUtils.writeBlockPos(maxPos));",
    "new": "tag.put(SerializationConstants.MAX, mekanism.api.LegacyNbtAccess.writeBlockPos(maxPos));"
  },
  {
    "file": "main/java/mekanism/common/block/BlockRadioactiveWasteBarrel.java",
    "old": "player.sendSystemMessage(text);",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, text);"
  },
  {
    "file": "main/java/mekanism/common/item/ItemGeigerCounter.java",
    "old": "player.sendSystemMessage(MekanismLang.RADIATION_EXPOSURE.translateColored(EnumColor.GRAY, severityColor,",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.RADIATION_EXPOSURE.translateColored(EnumColor.GRAY, severityColor,"
  },
  {
    "file": "main/java/mekanism/common/item/ItemGeigerCounter.java",
    "old": "player.sendSystemMessage(MekanismLang.RADIATION_DECAY_TIME.translateColored(EnumColor.GRAY,",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.RADIATION_DECAY_TIME.translateColored(EnumColor.GRAY,"
  },
  {
    "file": "main/java/mekanism/common/item/ItemSeismicReader.java",
    "old": "player.sendSystemMessage(MekanismUtils.logFormat(EnumColor.RED, MekanismLang.NO_VIBRATIONS));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismUtils.logFormat(EnumColor.RED, MekanismLang.NO_VIBRATIONS));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemSeismicReader.java",
    "old": "player.sendSystemMessage(MekanismUtils.logFormat(EnumColor.RED, MekanismLang.NEEDS_ENERGY));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismUtils.logFormat(EnumColor.RED, MekanismLang.NEEDS_ENERGY));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(MekanismLang.NETWORK_READER_BORDER.translateColored(EnumColor.GRAY, \"-------------\", EnumColor.DARK_BLUE,",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.NETWORK_READER_BORDER.translateColored(EnumColor.GRAY, \"-------------\", EnumColor.DARK_BLUE,"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(TextComponentUtil.build(EnumColor.DARK_GRAY, component));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, TextComponentUtil.build(EnumColor.DARK_GRAY, component));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(MekanismLang.NETWORK_READER_TRANSMITTERS.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, transmitterNetwork.transmittersSize()));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.NETWORK_READER_TRANSMITTERS.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, transmitterNetwork.transmittersSize()));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(MekanismLang.NETWORK_READER_ACCEPTORS.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, transmitterNetwork.getAcceptorCount()));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.NETWORK_READER_ACCEPTORS.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, transmitterNetwork.getAcceptorCount()));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(MekanismLang.NO_NETWORK.translate());",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.NO_NETWORK.translate());"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(MekanismLang.NETWORK_READER_CONNECTED_SIDES.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY,",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.NETWORK_READER_CONNECTED_SIDES.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY,"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(MekanismLang.NETWORK_READER_TEMPERATURE.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, temp));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismLang.NETWORK_READER_TEMPERATURE.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, temp));"
  },
  {
    "file": "main/java/mekanism/common/item/ItemNetworkReader.java",
    "old": "player.sendSystemMessage(langEntry.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, toSend));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, langEntry.translateColored(EnumColor.GRAY, EnumColor.DARK_GRAY, toSend));"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/RadiationSource.java",
    "old": "tag.put(SerializationConstants.POS, NbtUtils.writeBlockPos(pos));",
    "new": "tag.put(SerializationConstants.POS, mekanism.api.LegacyNbtAccess.writeBlockPos(pos));"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/RadiationSource.java",
    "old": "Optional<BlockPos> blockPos = NbtUtils.readBlockPos(nbt, SerializationConstants.POS);",
    "new": "Optional<BlockPos> blockPos = mekanism.api.LegacyNbtAccess.readBlockPos(nbt, SerializationConstants.POS);"
  },
  {
    "file": "main/java/mekanism/common/lib/security/SecurityUtils.java",
    "old": "player.sendSystemMessage(MekanismUtils.logFormat(EnumColor.RED, MekanismLang.NO_ACCESS));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismUtils.logFormat(EnumColor.RED, MekanismLang.NO_ACCESS));"
  },
  {
    "file": "main/java/mekanism/common/lib/security/ItemSecurityUtils.java",
    "old": "player.sendSystemMessage(MekanismUtils.logFormat(MekanismLang.NOW_OWN));",
    "new": "mekanism.api.LegacyNbtAccess.sendPlayerMessage(player, MekanismUtils.logFormat(MekanismLang.NOW_OWN));"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityBoundingBlock.java",
    "old": "nbtTags.put(SerializationConstants.MAIN, NbtUtils.writeBlockPos(mainPos));",
    "new": "nbtTags.put(SerializationConstants.MAIN, mekanism.api.LegacyNbtAccess.writeBlockPos(mainPos));"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityBoundingBlock.java",
    "old": "updateTag.put(SerializationConstants.MAIN, NbtUtils.writeBlockPos(mainPos));",
    "new": "updateTag.put(SerializationConstants.MAIN, mekanism.api.LegacyNbtAccess.writeBlockPos(mainPos));"
  },
  {
    "file": "main/java/mekanism/client/gui/VirtualSlotContainerScreen.java",
    "old": "if (hasShiftDown()) {",
    "new": "if (net.minecraft.client.Minecraft.getInstance().hasShiftDown()) {"
  },
  {
    "file": "main/java/mekanism/client/gui/GuiFilterHolder.java",
    "old": "GuiInteraction interaction = hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_TOP : GuiInteraction.MOVE_FILTER_UP;",
    "new": "GuiInteraction interaction = net.minecraft.client.Minecraft.getInstance().hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_TOP : GuiInteraction.MOVE_FILTER_UP;"
  },
  {
    "file": "main/java/mekanism/client/gui/GuiFilterHolder.java",
    "old": "GuiInteraction interaction = hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_BOTTOM : GuiInteraction.MOVE_FILTER_DOWN;",
    "new": "GuiInteraction interaction = net.minecraft.client.Minecraft.getInstance().hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_BOTTOM : GuiInteraction.MOVE_FILTER_DOWN;"
  },
  {
    "file": "main/java/mekanism/client/gui/machine/GuiDigitalMinerConfig.java",
    "old": "if (hasShiftDown()) {",
    "new": "if (net.minecraft.client.Minecraft.getInstance().hasShiftDown()) {"
  },
  {
    "file": "main/java/mekanism/client/gui/GuiModificationStation.java",
    "old": "return PacketUtils.sendToServer(new PacketRemoveModule(gui.tile.getBlockPos(), gui.selectedModule.getDataHolder(), hasShiftDown()));",
    "new": "return PacketUtils.sendToServer(new PacketRemoveModule(gui.tile.getBlockPos(), gui.selectedModule.getDataHolder(), net.minecraft.client.Minecraft.getInstance().hasShiftDown()));"
  },
  {
    "file": "main/java/mekanism/client/gui/qio/GuiQIORedstoneAdapter.java",
    "old": "if (stack.isEmpty() == hasShiftDown()) {",
    "new": "if (stack.isEmpty() == net.minecraft.client.Minecraft.getInstance().hasShiftDown()) {"
  },
  {
    "file": "main/java/mekanism/client/gui/qio/GuiQIORedstoneAdapter.java",
    "old": "}, 1.0F, () -> hasShiftDown() ? MekanismSounds.BEEP_OFF.get() : MekanismSounds.BEEP_ON.get()).setGhostHandler((IGhostItemConsumer) ingredient -> {",
    "new": "}, 1.0F, () -> net.minecraft.client.Minecraft.getInstance().hasShiftDown() ? MekanismSounds.BEEP_OFF.get() : MekanismSounds.BEEP_ON.get()).setGhostHandler((IGhostItemConsumer) ingredient -> {"
  },
  {
    "file": "main/java/mekanism/client/gui/qio/GuiQIOFilterHandler.java",
    "old": "GuiInteraction interaction = hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_TOP : GuiInteraction.MOVE_FILTER_UP;",
    "new": "GuiInteraction interaction = net.minecraft.client.Minecraft.getInstance().hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_TOP : GuiInteraction.MOVE_FILTER_UP;"
  },
  {
    "file": "main/java/mekanism/client/gui/qio/GuiQIOFilterHandler.java",
    "old": "GuiInteraction interaction = hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_BOTTOM : GuiInteraction.MOVE_FILTER_DOWN;",
    "new": "GuiInteraction interaction = net.minecraft.client.Minecraft.getInstance().hasShiftDown() ? GuiInteraction.MOVE_FILTER_TO_BOTTOM : GuiInteraction.MOVE_FILTER_DOWN;"
  },
  {
    "file": "main/java/mekanism/client/gui/qio/GuiQIOItemViewer.java",
    "old": "menu.pauseSorting(hasShiftDown());",
    "new": "menu.pauseSorting(net.minecraft.client.Minecraft.getInstance().hasShiftDown());"
  },
  {
    "file": "main/java/mekanism/client/gui/item/GuiDictionary.java",
    "old": "if (button == GLFW.GLFW_MOUSE_BUTTON_LEFT && hasShiftDown() && !target.hasTarget()) {",
    "new": "if (button == GLFW.GLFW_MOUSE_BUTTON_LEFT && net.minecraft.client.Minecraft.getInstance().hasShiftDown() && !target.hasTarget()) {"
  },
  {
    "file": "main/java/mekanism/client/gui/GuiLogisticalSorter.java",
    "old": "return PacketUtils.sendToServer(new PacketGuiInteract(GuiInteraction.CHANGE_COLOR, tile, hasShiftDown() ? -1 : TransporterUtils.getColorIndex(TransporterUtils.increment(tile.color))));",
    "new": "return PacketUtils.sendToServer(new PacketGuiInteract(GuiInteraction.CHANGE_COLOR, tile, net.minecraft.client.Minecraft.getInstance().hasShiftDown() ? -1 : TransporterUtils.getColorIndex(TransporterUtils.increment(tile.color))));"
  }
]
message_pos_changed = 0
for fix in MESSAGE_AND_POS_FIXES:
    path = SRC / fix["file"]
    lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    for idx, line in enumerate(lines):
        if line.strip() == fix["old"]:
            lines[idx] = line.replace(fix["old"], fix["new"], 1)
            message_pos_changed += 1
    path.write_bytes("".join(lines).encode("utf-8"))
print(f"Message and position migration: {message_pos_changed} lines changed")
helper_data = helper.read_text(encoding="utf-8")
helper_data = helper_data.rstrip()[:-1] + """
    public static void sendPlayerMessage(net.minecraft.world.entity.player.Player player, net.minecraft.network.chat.Component message) {
        if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
            serverPlayer.sendSystemMessage(message);
        } else {
            player.displayClientMessage(message, false);
        }
    }
    public static java.util.Optional<net.minecraft.core.BlockPos> readBlockPos(CompoundTag tag, String key) {
        return tag.read(key, net.minecraft.core.BlockPos.CODEC);
    }
    public static Tag writeBlockPos(net.minecraft.core.BlockPos pos) {
        return net.minecraft.core.BlockPos.CODEC.encodeStart(net.minecraft.nbt.NbtOps.INSTANCE, pos).getOrThrow();
    }
}
"""
helper.write_text(helper_data, encoding="utf-8")

# Seventh pass: verified registry value/holder distinction and typed NBT defaults.
REGISTRY_NBT_FIXES = [
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/DeferredHolder.java",
    "old": "return (Registry<R>) BuiltInRegistries.REGISTRY.get(this.key.registry());",
    "new": "return (Registry<R>) BuiltInRegistries.REGISTRY.getValue(this.key.registry());"
  },
  {
    "file": "api/java/mekanism/api/text/TextComponentUtil.java",
    "old": "case Item item -> current = item.getDescription().copy();",
    "new": "case Item item -> current = item.getName().copy();"
  },
  {
    "file": "api/java/mekanism/api/text/TextComponentUtil.java",
    "old": "current = item.getDescription().copy();",
    "new": "current = item.getName().copy();"
  },
  {
    "file": "api/java/mekanism/api/datamaps/chemical/ChemicalSolidTag.java",
    "old": "return BuiltInRegistries.ITEM.getTag(solidRepresentation);",
    "new": "return BuiltInRegistries.ITEM.get(solidRepresentation);"
  },
  {
    "file": "api/java/mekanism/api/recipes/ingredients/chemical/TagChemicalIngredient.java",
    "old": "return MekanismAPI.CHEMICAL_REGISTRY.getTag(tag())",
    "new": "return MekanismAPI.CHEMICAL_REGISTRY.get(tag())"
  },
  {
    "file": "api/java/mekanism/api/recipes/ingredients/chemical/TagChemicalIngredient.java",
    "old": "Optional<Named<Chemical>> registryTag = MekanismAPI.CHEMICAL_REGISTRY.getTag(tag());",
    "new": "Optional<Named<Chemical>> registryTag = MekanismAPI.CHEMICAL_REGISTRY.get(tag());"
  },
  {
    "file": "api/java/mekanism/api/Upgrade.java",
    "old": "int installed = Math.max(compound.getInt(SerializationConstants.AMOUNT), 0);",
    "new": "int installed = Math.max(compound.getInt(SerializationConstants.AMOUNT).orElse(0), 0);"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/registries/DeferredRegister.java",
    "old": "return (Registry<T>) net.minecraft.core.registries.BuiltInRegistries.REGISTRY.get(this.registryKey.identifier());",
    "new": "return (Registry<T>) net.minecraft.core.registries.BuiltInRegistries.REGISTRY.getValue(this.registryKey.identifier());"
  },
  {
    "file": "main/java/mekanism/common/integration/computer/BaseComputerHelper.java",
    "old": "return BuiltInRegistries.ITEM.get(itemName);",
    "new": "return BuiltInRegistries.ITEM.getValue(itemName);"
  },
  {
    "file": "main/java/mekanism/common/content/oredictionificator/OredictionificatorFilter.java",
    "old": "filterTag = filterLocation == null ? null : getRegistry().getTag(filterLocation).orElse(null);",
    "new": "filterTag = filterLocation == null ? null : getRegistry().get(filterLocation).orElse(null);"
  },
  {
    "file": "main/java/mekanism/common/content/oredictionificator/OredictionificatorFilter.java",
    "old": "if (filterLocation != null && getRegistry().getTag(filterLocation).isPresent()) {",
    "new": "if (filterLocation != null && getRegistry().get(filterLocation).isPresent()) {"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/Transmitter.java",
    "old": "int[] raw = tag.getIntArray(SerializationConstants.CONNECTION);",
    "new": "int[] raw = tag.getIntArray(SerializationConstants.CONNECTION).orElse(new int[0]);"
  },
  {
    "file": "main/java/mekanism/common/lib/frequency/FrequencyManager.java",
    "old": "DataResult<FREQ> parsed = codec.parse(registryOps, list.getCompound(i));",
    "new": "DataResult<FREQ> parsed = codec.parse(registryOps, list.getCompoundOrEmpty(i));"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentEjector.java",
    "old": "int[] colors = ejectorNBT.getIntArray(SerializationConstants.INPUT_COLOR);",
    "new": "int[] colors = ejectorNBT.getIntArray(SerializationConstants.INPUT_COLOR).orElse(new int[0]);"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentConfig.java",
    "old": "int[] sideData = configNBT.getIntArray(configKey);",
    "new": "int[] sideData = configNBT.getIntArray(configKey).orElse(new int[0]);"
  },
  {
    "file": "main/java/mekanism/common/lib/multiblock/MultiblockCache.java",
    "old": "tag.putInt(getStoredTagKey(), Math.max(stored, tag.getInt(getStoredTagKey())));",
    "new": "tag.putInt(getStoredTagKey(), Math.max(stored, tag.getInt(getStoredTagKey()).orElse(0)));"
  },
  {
    "file": "main/java/mekanism/common/content/filter/FilterManager.java",
    "old": "DataResult<IFilter<?>> decoded = BaseFilter.GENERIC_CODEC.parse(serializationContext, tagList.getCompound(i));",
    "new": "DataResult<IFilter<?>> decoded = BaseFilter.GENERIC_CODEC.parse(serializationContext, tagList.getCompoundOrEmpty(i));"
  },
  {
    "file": "main/java/mekanism/common/content/network/transmitter/DiversionTransporter.java",
    "old": "int[] modeIndices = tag.getIntArray(SerializationConstants.MODE);",
    "new": "int[] modeIndices = tag.getIntArray(SerializationConstants.MODE).orElse(new int[0]);"
  },
  {
    "file": "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "old": "loadItemData(nbt.getCompound(SerializationConstants.ITEMS), provider);",
    "new": "loadItemData(nbt.getCompoundOrEmpty(SerializationConstants.ITEMS), provider);"
  },
  {
    "file": "main/java/mekanism/common/tile/factory/TileEntityFactory.java",
    "old": "int[] savedProgress = nbt.getIntArray(SerializationConstants.PROGRESS);",
    "new": "int[] savedProgress = nbt.getIntArray(SerializationConstants.PROGRESS).orElse(new int[0]);"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "int[] list = nbt.getIntArray(key);",
    "new": "int[] list = nbt.getIntArray(key).orElse(new int[0]);"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getByte(key));",
    "new": "setter.accept(nbt.getByte(key).orElse((byte) 0));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getBoolean(key));",
    "new": "setter.accept(nbt.getBoolean(key).orElse(false));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getShort(key));",
    "new": "setter.accept(nbt.getShort(key).orElse((short) 0));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getLong(key));",
    "new": "setter.accept(nbt.getLong(key).orElse(0L));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getFloat(key));",
    "new": "setter.accept(nbt.getFloat(key).orElse(0F));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getByteArray(key));",
    "new": "setter.accept(nbt.getByteArray(key).orElse(new byte[0]));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getIntArray(key));",
    "new": "setter.accept(nbt.getIntArray(key).orElse(new int[0]));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "setter.accept(nbt.getLongArray(key));",
    "new": "setter.accept(nbt.getLongArray(key).orElse(new long[0]));"
  },
  {
    "file": "main/java/mekanism/common/util/NBTUtils.java",
    "old": "Identifier value = Identifier.tryParse(nbt.getString(key));",
    "new": "Identifier value = Identifier.tryParse(nbt.getString(key).orElse(\"\"));"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIODriveArray.java",
    "old": "byte[] status = tag.getByteArray(SerializationConstants.DRIVES);",
    "new": "byte[] status = tag.getByteArray(SerializationConstants.DRIVES).orElse(new byte[0]);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDimensionalStabilizer.java",
    "old": "byte[] chunksToLoad = dataMap.getByteArray(SerializationConstants.STABILIZER_CHUNKS_TO_LOAD);",
    "new": "byte[] chunksToLoad = dataMap.getByteArray(SerializationConstants.STABILIZER_CHUNKS_TO_LOAD).orElse(new byte[0]);"
  },
  {
    "file": "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "old": "tag.getDouble(SerializationConstants.MAGNITUDE),",
    "new": "tag.getDouble(SerializationConstants.MAGNITUDE).orElse(0D),"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityOredictionificator.java",
    "old": "if (BuiltInRegistries.ITEM.getTag(TagKey.create(Registries.ITEM, tag)).isPresent()) {",
    "new": "if (BuiltInRegistries.ITEM.get(TagKey.create(Registries.ITEM, tag)).isPresent()) {"
  },
  {
    "file": "main/java/mekanism/common/tile/factory/TileEntityItemStackChemicalToItemStackFactory.java",
    "old": "long[] savedUsed = nbt.getLongArray(SerializationConstants.USED_SO_FAR);",
    "new": "long[] savedUsed = nbt.getLongArray(SerializationConstants.USED_SO_FAR).orElse(new long[0]);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIORedstoneAdapter.java",
    "old": "Item item = BuiltInRegistries.ITEM.get(itemName);",
    "new": "Item item = BuiltInRegistries.ITEM.getValue(itemName);"
  },
  {
    "file": "main/java/mekanism/common/integration/computer/SpecialConverters.java",
    "old": "return BuiltInRegistries.ITEM.get(itemName);",
    "new": "return BuiltInRegistries.ITEM.getValue(itemName);"
  },
  {
    "file": "main/java/mekanism/client/recipe_viewer/jei/JEIAliasHelper.java",
    "old": "return registry.getTag(tag)",
    "new": "return registry.get(tag)"
  },
  {
    "file": "main/java/mekanism/client/recipe_viewer/jei/ChemicalStackHelper.java",
    "old": "Optional<Named<Chemical>> optionalTag = MekanismAPI.CHEMICAL_REGISTRY.getTag(tagKey);",
    "new": "Optional<Named<Chemical>> optionalTag = MekanismAPI.CHEMICAL_REGISTRY.get(tagKey);"
  },
  {
    "file": "main/java/mekanism/client/recipe_viewer/RecipeViewerUtils.java",
    "old": "BuiltInRegistries.ITEM.getTag(oreTag).ifPresent(tags::add);",
    "new": "BuiltInRegistries.ITEM.get(oreTag).ifPresent(tags::add);"
  },
  {
    "file": "fabric/java/mekanism/fabric/client/ScreenshotDriver.java",
    "old": "return BuiltInRegistries.BLOCK.get(Identifier.fromNamespaceAndPath(\"mekanism\", id));",
    "new": "return BuiltInRegistries.BLOCK.getValue(Identifier.fromNamespaceAndPath(\"mekanism\", id));"
  },
  {
    "file": "fabric/java/mekanism/fabric/bridge/ModBusLifecycle.java",
    "old": "Registry<?> registry = BuiltInRegistries.REGISTRY.get(key.identifier());",
    "new": "Registry<?> registry = BuiltInRegistries.REGISTRY.getValue(key.identifier());"
  },
  {
    "file": "fabric/java/mekanism/neoshim/neoforge/fluids/crafting/TagFluidIngredient.java",
    "old": "return BuiltInRegistries.FLUID.getTag(tag).stream().flatMap(named -> named.stream()).filter(FluidIngredient::isNotEmptyFluid)",
    "new": "return BuiltInRegistries.FLUID.get(tag).stream().flatMap(named -> named.stream()).filter(FluidIngredient::isNotEmptyFluid)"
  }
]
registry_nbt_changed = 0
for fix in REGISTRY_NBT_FIXES:
    path = SRC / fix["file"]
    lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    for idx, line in enumerate(lines):
        if line.strip() == fix["old"]:
            lines[idx] = line.replace(fix["old"], fix["new"], 1)
            registry_nbt_changed += 1
    path.write_bytes("".join(lines).encode("utf-8"))
print(f"Registry/NBT migration: {registry_nbt_changed} lines changed")

# Eighth pass: use explicit component type values instead of obsolete nested-interface injection.
COMPONENT_FIXES = [
  {
    "file": "main/java/mekanism/common/attachments/containers/ContainerType.java",
    "old": "ATTACHED attachedData = input.get(component);",
    "new": "ATTACHED attachedData = input.get(component.get());"
  },
  {
    "file": "main/java/mekanism/common/tile/base/TileEntityMekanism.java",
    "old": "FilterAware filterAware = input.get(MekanismDataComponents.FILTER_AWARE);",
    "new": "FilterAware filterAware = input.get(MekanismDataComponents.FILTER_AWARE.get());"
  },
  {
    "file": "main/java/mekanism/common/tile/base/TileEntityMekanism.java",
    "old": "setControlType(input.getOrDefault(MekanismDataComponents.REDSTONE_CONTROL, getControlType()));",
    "new": "setControlType(input.getOrDefault(MekanismDataComponents.REDSTONE_CONTROL.get(), getControlType()));"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentUpgrade.java",
    "old": "UpgradeAware upgradeAware = input.get(MekanismDataComponents.UPGRADES);",
    "new": "UpgradeAware upgradeAware = input.get(MekanismDataComponents.UPGRADES.get());"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentSecurity.java",
    "old": "securityMode = input.getOrDefault(MekanismDataComponents.SECURITY, securityMode);",
    "new": "securityMode = input.getOrDefault(MekanismDataComponents.SECURITY.get(), securityMode);"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentSecurity.java",
    "old": "setOwnerUUID(input.getOrDefault(MekanismDataComponents.OWNER, ownerUUID));",
    "new": "setOwnerUUID(input.getOrDefault(MekanismDataComponents.OWNER.get(), ownerUUID));"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentEjector.java",
    "old": "AttachedEjector ejector = input.get(MekanismDataComponents.EJECTOR);",
    "new": "AttachedEjector ejector = input.get(MekanismDataComponents.EJECTOR.get());"
  },
  {
    "file": "main/java/mekanism/common/tile/component/TileComponentConfig.java",
    "old": "AttachedSideConfig sideConfig = input.get(MekanismDataComponents.SIDE_CONFIG);",
    "new": "AttachedSideConfig sideConfig = input.get(MekanismDataComponents.SIDE_CONFIG.get());"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setRadius(Math.min(input.getOrDefault(MekanismDataComponents.RADIUS, radius), MekanismConfig.general.minerMaxRadius.get()));",
    "new": "setRadius(Math.min(input.getOrDefault(MekanismDataComponents.RADIUS.get(), radius), MekanismConfig.general.minerMaxRadius.get()));"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "int newMinY = input.getOrDefault(MekanismDataComponents.MIN_Y, minY);",
    "new": "int newMinY = input.getOrDefault(MekanismDataComponents.MIN_Y.get(), minY);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "int newMaxY = input.getOrDefault(MekanismDataComponents.MAX_Y, minY);",
    "new": "int newMaxY = input.getOrDefault(MekanismDataComponents.MAX_Y.get(), minY);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "doEject = input.getOrDefault(MekanismDataComponents.EJECT, doEject);",
    "new": "doEject = input.getOrDefault(MekanismDataComponents.EJECT.get(), doEject);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "doPull = input.getOrDefault(MekanismDataComponents.PULL, doPull);",
    "new": "doPull = input.getOrDefault(MekanismDataComponents.PULL.get(), doPull);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "setSilkTouch(input.getOrDefault(MekanismDataComponents.SILK_TOUCH, silkTouch));",
    "new": "setSilkTouch(input.getOrDefault(MekanismDataComponents.SILK_TOUCH.get(), silkTouch));"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "inverse = input.getOrDefault(MekanismDataComponents.INVERSE, inverse);",
    "new": "inverse = input.getOrDefault(MekanismDataComponents.INVERSE.get(), inverse);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "inverseReplaceTarget = input.getOrDefault(MekanismDataComponents.REPLACE_STACK, inverseReplaceTarget);",
    "new": "inverseReplaceTarget = input.getOrDefault(MekanismDataComponents.REPLACE_STACK.get(), inverseReplaceTarget);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "inverseRequiresReplacement = input.getOrDefault(MekanismDataComponents.INVERSE_REQUIRES_REPLACE, inverseRequiresReplacement);",
    "new": "inverseRequiresReplacement = input.getOrDefault(MekanismDataComponents.INVERSE_REQUIRES_REPLACE.get(), inverseRequiresReplacement);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDigitalMiner.java",
    "old": "overflow.putAll(input.getOrDefault(MekanismDataComponents.OVERFLOW_AWARE, OverflowAware.EMPTY).overflow());",
    "new": "overflow.putAll(input.getOrDefault(MekanismDataComponents.OVERFLOW_AWARE.get(), OverflowAware.EMPTY).overflow());"
  },
  {
    "file": "main/java/mekanism/common/tile/factory/TileEntityFactory.java",
    "old": "sorting = input.getOrDefault(MekanismDataComponents.SORTING, sorting);",
    "new": "sorting = input.getOrDefault(MekanismDataComponents.SORTING.get(), sorting);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityDimensionalStabilizer.java",
    "old": "StabilizedChunks chunksToLoad = input.getOrDefault(MekanismDataComponents.STABILIZER_CHUNKS, StabilizedChunks.NONE);",
    "new": "StabilizedChunks chunksToLoad = input.getOrDefault(MekanismDataComponents.STABILIZER_CHUNKS.get(), StabilizedChunks.NONE);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIODashboard.java",
    "old": "insertIntoFrequency = input.getOrDefault(MekanismDataComponents.INSERT_INTO_FREQUENCY, insertIntoFrequency);",
    "new": "insertIntoFrequency = input.getOrDefault(MekanismDataComponents.INSERT_INTO_FREQUENCY.get(), insertIntoFrequency);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityChemicalTank.java",
    "old": "dumping = input.getOrDefault(MekanismDataComponents.DUMP_MODE, dumping);",
    "new": "dumping = input.getOrDefault(MekanismDataComponents.DUMP_MODE.get(), dumping);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityFluidTank.java",
    "old": "editMode = input.getOrDefault(MekanismDataComponents.EDIT_MODE, editMode);",
    "new": "editMode = input.getOrDefault(MekanismDataComponents.EDIT_MODE.get(), editMode);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityPersonalStorage.java",
    "old": "UUID owner = input.get(MekanismDataComponents.OWNER);",
    "new": "UUID owner = input.get(MekanismDataComponents.OWNER.get());"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityPersonalStorage.java",
    "old": "input.get(MekanismDataComponents.PERSONAL_STORAGE_ID), owner).orElse(null);",
    "new": "input.get(MekanismDataComponents.PERSONAL_STORAGE_ID.get()), owner).orElse(null);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityBin.java",
    "old": "binSlot.setLockStack(input.getOrDefault(MekanismDataComponents.LOCK, LockData.EMPTY).lock());",
    "new": "binSlot.setLockStack(input.getOrDefault(MekanismDataComponents.LOCK.get(), LockData.EMPTY).lock());"
  },
  {
    "file": "main/java/mekanism/common/tile/laser/TileEntityLaserAmplifier.java",
    "old": "updateMinThreshold(input.getOrDefault(MekanismDataComponents.MIN_THRESHOLD, minThreshold));",
    "new": "updateMinThreshold(input.getOrDefault(MekanismDataComponents.MIN_THRESHOLD.get(), minThreshold));"
  },
  {
    "file": "main/java/mekanism/common/tile/laser/TileEntityLaserAmplifier.java",
    "old": "updateMaxThreshold(input.getOrDefault(MekanismDataComponents.MAX_THRESHOLD, maxThreshold));",
    "new": "updateMaxThreshold(input.getOrDefault(MekanismDataComponents.MAX_THRESHOLD.get(), maxThreshold));"
  },
  {
    "file": "main/java/mekanism/common/tile/laser/TileEntityLaserAmplifier.java",
    "old": "setDelay(input.getOrDefault(MekanismDataComponents.DELAY, delay));",
    "new": "setDelay(input.getOrDefault(MekanismDataComponents.DELAY.get(), delay));"
  },
  {
    "file": "main/java/mekanism/common/tile/laser/TileEntityLaserAmplifier.java",
    "old": "outputMode = input.getOrDefault(MekanismDataComponents.REDSTONE_OUTPUT, outputMode);",
    "new": "outputMode = input.getOrDefault(MekanismDataComponents.REDSTONE_OUTPUT.get(), outputMode);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "color = input.get(MekanismDataComponents.COLOR);",
    "new": "color = input.get(MekanismDataComponents.COLOR.get());"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "autoEject = input.getOrDefault(MekanismDataComponents.EJECT, autoEject);",
    "new": "autoEject = input.getOrDefault(MekanismDataComponents.EJECT.get(), autoEject);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "roundRobin = input.getOrDefault(MekanismDataComponents.ROUND_ROBIN, roundRobin);",
    "new": "roundRobin = input.getOrDefault(MekanismDataComponents.ROUND_ROBIN.get(), roundRobin);"
  },
  {
    "file": "main/java/mekanism/common/tile/TileEntityLogisticalSorter.java",
    "old": "singleItem = input.getOrDefault(MekanismDataComponents.SINGLE_ITEM, singleItem);",
    "new": "singleItem = input.getOrDefault(MekanismDataComponents.SINGLE_ITEM.get(), singleItem);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityRotaryCondensentrator.java",
    "old": "mode = input.getOrDefault(MekanismDataComponents.ROTARY_MODE, mode);",
    "new": "mode = input.getOrDefault(MekanismDataComponents.ROTARY_MODE.get(), mode);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityElectrolyticSeparator.java",
    "old": "dumpLeft = input.getOrDefault(MekanismDataComponents.DUMP_MODE, dumpLeft);",
    "new": "dumpLeft = input.getOrDefault(MekanismDataComponents.DUMP_MODE.get(), dumpLeft);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityElectrolyticSeparator.java",
    "old": "dumpRight = input.getOrDefault(MekanismDataComponents.SECONDARY_DUMP_MODE, dumpRight);",
    "new": "dumpRight = input.getOrDefault(MekanismDataComponents.SECONDARY_DUMP_MODE.get(), dumpRight);"
  },
  {
    "file": "main/java/mekanism/common/tile/machine/TileEntityResistiveHeater.java",
    "old": "energyContainer.updateEnergyUsage(input.getOrDefault(MekanismDataComponents.ENERGY_USAGE, BASE_USAGE));",
    "new": "energyContainer.updateEnergyUsage(input.getOrDefault(MekanismDataComponents.ENERGY_USAGE.get(), BASE_USAGE));"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIOExporter.java",
    "old": "exportWithoutFilter = input.getOrDefault(MekanismDataComponents.AUTO, exportWithoutFilter);",
    "new": "exportWithoutFilter = input.getOrDefault(MekanismDataComponents.AUTO.get(), exportWithoutFilter);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIOExporter.java",
    "old": "roundRobin = input.getOrDefault(MekanismDataComponents.ROUND_ROBIN, roundRobin);",
    "new": "roundRobin = input.getOrDefault(MekanismDataComponents.ROUND_ROBIN.get(), roundRobin);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIOImporter.java",
    "old": "importWithoutFilter = input.getOrDefault(MekanismDataComponents.AUTO, importWithoutFilter);",
    "new": "importWithoutFilter = input.getOrDefault(MekanismDataComponents.AUTO.get(), importWithoutFilter);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIORedstoneAdapter.java",
    "old": "itemType = input.getOrDefault(MekanismDataComponents.ITEM_TARGET, Optional.empty()).orElse(null);",
    "new": "itemType = input.getOrDefault(MekanismDataComponents.ITEM_TARGET.get(), Optional.empty()).orElse(null);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIORedstoneAdapter.java",
    "old": "count = input.getOrDefault(MekanismDataComponents.LONG_AMOUNT, count);",
    "new": "count = input.getOrDefault(MekanismDataComponents.LONG_AMOUNT.get(), count);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIORedstoneAdapter.java",
    "old": "fuzzy = input.getOrDefault(MekanismDataComponents.FUZZY, fuzzy);",
    "new": "fuzzy = input.getOrDefault(MekanismDataComponents.FUZZY.get(), fuzzy);"
  },
  {
    "file": "main/java/mekanism/common/tile/qio/TileEntityQIORedstoneAdapter.java",
    "old": "inverted = input.getOrDefault(MekanismDataComponents.INVERSE, inverted);",
    "new": "inverted = input.getOrDefault(MekanismDataComponents.INVERSE.get(), inverted);"
  }
]
component_changed = 0
for fix in COMPONENT_FIXES:
    path = SRC / fix["file"]
    lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    for idx, line in enumerate(lines):
        if line.strip() == fix["old"]:
            lines[idx] = line.replace(fix["old"], fix["new"], 1)
            component_changed += 1
    path.write_bytes("".join(lines).encode("utf-8"))
print(f"Component getter migration: {component_changed} lines changed")


# 1.21.11 equipment types: ArmorType is a standalone enum, not ArmorItem.Type.
# Keep legacy ArmorItem imports only where the old base class still needs porting.
for path in sorted(SRC.rglob("*.java")):
    data = path.read_text(encoding="utf-8")
    migrated = data.replace("net.minecraft.world.item.ArmorMaterials", "net.minecraft.world.item.equipment.ArmorMaterials")
    if "ArmorItem.Type" in migrated:
        migrated = migrated.replace("ArmorItem.Type", "ArmorType")
        if "import net.minecraft.world.item.equipment.ArmorType;" not in migrated:
            migrated = re.sub(r"(?m)^(package [^;]+;)", r"\1\n\nimport net.minecraft.world.item.equipment.ArmorType;", migrated, count=1)
    without_import = migrated.replace("import net.minecraft.world.item.ArmorItem;\n", "")
    if not re.search(r"\bArmorItem\b", without_import):
        migrated = without_import
    if migrated != data:
        path.write_text(migrated, encoding="utf-8")


# Batch 20: direct API migrations. Keep custom rendering pipelines and other
# semantic migrations separate; these replacements preserve vanilla behavior.
RENDER_METHODS = (
    "armorCutoutNoCull", "entityCutout", "entityCutoutNoCull",
    "entityCutoutNoCullZOffset", "entityTranslucent", "entityTranslucentEmissive",
    "entitySmoothCutout", "entityDecal", "entityNoOutline", "entityShadow",
    "itemEntityTranslucentCull", "beaconBeam", "eyes", "energySwirl",
    "leash", "waterMask", "outline", "armorEntityGlint", "glintTranslucent",
    "glint", "entityGlint", "crumbling", "text", "textBackground",
    "textIntensity", "textPolygonOffset", "textIntensityPolygonOffset",
    "textSeeThrough", "textBackgroundSeeThrough", "textIntensitySeeThrough",
    "lightning", "dragonRays", "dragonRaysDepth", "endPortal", "endGateway",
    "lines", "secondaryBlockOutline", "debugFilledBox",
)
render_pattern = r"\bRenderType(\.|::)(" + "|".join(RENDER_METHODS) + r")\b"
changed = 0
for path in sorted(SRC.rglob("*.java")):
    data = path.read_text(encoding="utf-8")
    migrated = data
    if "import net.minecraft.client.renderer.rendertype.RenderType;" in migrated:
        migrated = re.sub(render_pattern, r"RenderTypes\1\2", migrated)
        if migrated != data and "import net.minecraft.client.renderer.rendertype.RenderTypes;" not in migrated:
            migrated = migrated.replace(
                "import net.minecraft.client.renderer.rendertype.RenderType;",
                "import net.minecraft.client.renderer.rendertype.RenderType;\nimport net.minecraft.client.renderer.rendertype.RenderTypes;")
    # NETHERITE is now the material itself, rather than a registry holder.
    if "import net.minecraft.world.item.equipment.ArmorMaterials;" in migrated:
        migrated = migrated.replace("ArmorMaterials.NETHERITE.value()", "ArmorMaterials.NETHERITE")
    if migrated != data:
        path.write_text(migrated, encoding="utf-8")
        changed += 1
print(f"Vanilla render factory and armor material migration: {changed} files changed")

def migrate_file(relative, replacements):
    path = SRC / relative
    original = path.read_text(encoding="utf-8")
    updated = original
    for old, new in replacements:
        if old not in updated:
            print(f"Batch 20 skipped unmatched expression in {relative}: {old[:90]}")
        else:
            updated = updated.replace(old, new)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print(f"Batch 20 migrated: {relative}")

# Item HUD: use the actual equipped component, including non-vanilla armor.
migrate_file("main/java/mekanism/common/item/interfaces/IItemHUDProvider.java", [
    ("import net.minecraft.world.item.ArmorItem;", "import net.minecraft.core.component.DataComponents;\nimport net.minecraft.world.item.equipment.Equippable;"),
    ("if (stack.getItem() instanceof ArmorItem armor) {\n            addHUDStrings(list, player, stack, armor.getEquipmentSlot());", "Equippable armor = stack.get(DataComponents.EQUIPPABLE);\n        if (armor != null && armor.slot().isArmor()) {\n            addHUDStrings(list, player, stack, armor.slot());"),
])

# Ingredient now stores a holder set and exposes matching item holders as a stream.
# Retain the diagnostics, but report the serialized ingredient instead of removed
# Ingredient.Value / TagValue internals.
migrate_file("api/java/mekanism/api/recipes/ingredients/ItemStackIngredient.java", [
    ("import net.minecraft.world.item.crafting.Ingredient.TagValue;\n", ""),
    ("import net.minecraft.world.item.crafting.Ingredient.Value;\n", ""),
    ("return ingredient.ingredient().hasNoItems();", "return ingredient.ingredient().items().findAny().isEmpty();"),
    ("""            if (unsized.isSimple()) {
                if (unsized.isEmpty()) {
                    MekanismAPI.logger.error("Empty ingredient: {}", unsized);
                } else {
                    for (Value ingredientValue : unsized.getValues()) {
                        if (ingredientValue instanceof TagValue tagValue) {
                            MekanismAPI.logger.error("Empty tag: {}", tagValue);
                        } else {
                            MekanismAPI.logger.warn("Unknown value: {}", ingredientValue);
                        }
                    }
                }
            } else {
                MekanismAPI.logger.error("Empty ItemStackIngredient: {}", SerializerHelper.stringify(Ingredient.CODEC, unsized));
            }""",
     """            MekanismAPI.logger.error("Empty ItemStackIngredient: {}", SerializerHelper.stringify(Ingredient.CODEC, unsized));"""),
])

migrate_file("fabric/java/mekanism/neoshim/neoforge/common/crafting/SizedIngredient.java", [
    ("import java.util.Arrays;\n", ""),
    ("Ingredient.CODEC_NONEMPTY.fieldOf", "Ingredient.CODEC.fieldOf"),
    ("Arrays.stream(ingredient.getItems()).map(s -> s.copyWithCount(count))", "ingredient.items().map(holder -> new ItemStack(holder, count))"),
])

migrate_file("api/java/mekanism/api/recipes/ingredients/creator/IItemStackIngredientCreator.java", [
    ("return from(Ingredient.of(stack), amount);", "return from(Ingredient.of(stack.getItem()), amount);"),
    ("Ingredient.of(Arrays.stream(items).map(ItemStack::new))", "Ingredient.of(Arrays.stream(items).map(Holder::value))"),
])


# Batch 21: move Mekanism armor definitions from removed registries to
# component-backed items. Keep the existing configured attributes and slots.
armor_registry = SRC / "main/java/mekanism/common/registries/MekanismArmorMaterials.java"
armor_registry.write_text("""package mekanism.common.registries;

import java.util.Map;
import java.util.function.Supplier;
import mekanism.common.Mekanism;
import mekanism.common.config.MekanismConfig;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAssets;

public final class MekanismArmorMaterials {
    private MekanismArmorMaterials() {}

    private static ArmorMaterial create(String name, Map<ArmorType, Integer> defense, int enchantability, float toughness, float knockback) {
        return new ArmorMaterial(1, defense, enchantability, SoundEvents.ARMOR_EQUIP_GENERIC, toughness, knockback,
              TagKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(Mekanism.MODID, "no_armor_repair")),
              ResourceKey.create(EquipmentAssets.ROOT_ID, Identifier.fromNamespaceAndPath(Mekanism.MODID, name)));
    }

    public static final Supplier<ArmorMaterial> HAZMAT = () -> create("hazmat", Map.of(), 0, 0, 0);
    public static final Supplier<ArmorMaterial> SCUBA_MASK = () -> create("scuba_mask", Map.of(), 9, 0, 0);
    public static final Supplier<ArmorMaterial> SCUBA_GEAR = () -> create("scuba_gear", Map.of(), 0, 0, 0);
    public static final Supplier<ArmorMaterial> FREE_RUNNERS = () -> create("free_runners", Map.of(), 0, 0, 0);
    public static final Supplier<ArmorMaterial> JETPACK = () -> create("jetpack", Map.of(), 0, 0, 0);
    public static final Supplier<ArmorMaterial> ARMORED_FREE_RUNNERS = () -> create("armored_free_runners",
          Map.of(ArmorType.BOOTS, MekanismConfig.startup.armoredFreeRunnerArmor.get()), 0,
          MekanismConfig.startup.armoredFreeRunnerToughness.get(), MekanismConfig.startup.armoredFreeRunnerKnockbackResistance.get());
    public static final Supplier<ArmorMaterial> ARMORED_JETPACK = () -> create("armored_jetpack",
          Map.of(ArmorType.CHESTPLATE, MekanismConfig.startup.armoredJetpackArmor.get()), 0,
          MekanismConfig.startup.armoredJetpackToughness.get(), MekanismConfig.startup.armoredJetpackKnockbackResistance.get());
    public static final Supplier<ArmorMaterial> MEKASUIT = () -> create("mekasuit",
          Map.of(ArmorType.BOOTS, MekanismConfig.startup.mekaSuitBootsArmor.get(),
                ArmorType.LEGGINGS, MekanismConfig.startup.mekaSuitPantsArmor.get(),
                ArmorType.CHESTPLATE, MekanismConfig.startup.mekaSuitBodyArmorArmor.get(),
                ArmorType.HELMET, MekanismConfig.startup.mekaSuitHelmetArmor.get()), 0,
          MekanismConfig.startup.mekaSuitToughness.get(), MekanismConfig.startup.mekaSuitKnockbackResistance.get());
}
""", encoding="utf-8")

gear = SRC / "main/java/mekanism/common/item/gear"
(gear / "MekanismArmorItem.java").write_text("""package mekanism.common.item.gear;

import java.util.function.Supplier;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.Equippable;

/** Shared component-backed base for the former ArmorItem subclasses. */
public abstract class MekanismArmorItem extends Item {
    protected final ArmorMaterial material;
    protected final ArmorType type;

    protected MekanismArmorItem(Supplier<ArmorMaterial> material, ArmorType type, Properties properties) {
        this(material.get(), type, properties);
    }

    private MekanismArmorItem(ArmorMaterial material, ArmorType type, Properties properties) {
        super(applyProperties(material, type, properties));
        this.material = material;
        this.type = type;
    }

    private static Properties applyProperties(ArmorMaterial material, ArmorType type, Properties props) {
        Equippable.Builder equipment = Equippable.builder(type.getSlot()).setEquipSound(material.equipSound())
              .setDamageOnHurt(false);
        if ("hazmat".equals(material.assetId().identifier().getPath())) {
            equipment.setAsset(material.assetId());
        }
        props.stacksTo(1).component(DataComponents.EQUIPPABLE, equipment.build())
              .component(DataComponents.ATTRIBUTE_MODIFIERS, material.createAttributes(type));
        if (material.enchantmentValue() > 0) {
            props.enchantable(material.enchantmentValue());
        }
        return props;
    }

    public ArmorType getType() { return type; }
    public EquipmentSlot getEquipmentSlot() { return type.getSlot(); }
    public ArmorMaterial getMaterial() { return material; }
}
""", encoding="utf-8")

for path in sorted(gear.glob("*.java")):
    if path.name == "MekanismArmorItem.java":
        continue
    data = path.read_text(encoding="utf-8")
    updated = data.replace("import net.minecraft.world.item.ArmorItem;\n", "")
    updated = updated.replace("extends ArmorItem", "extends MekanismArmorItem")
    if "Holder<ArmorMaterial>" in updated:
        updated = updated.replace("Holder<ArmorMaterial>", "Supplier<ArmorMaterial>")
        if "import java.util.function.Supplier;" not in updated:
            updated = re.sub(r"(?m)^(package [^;]+;)", r"\1\n\nimport java.util.function.Supplier;", updated, count=1)
    if path.name == "ItemHazmatSuitArmor.java":
        updated = updated.replace("Type armorType", "ArmorType armorType").replace("getShieldingByArmor(Type type)", "getShieldingByArmor(ArmorType type)")
        if "import net.minecraft.world.item.equipment.ArmorType;" not in updated:
            updated = re.sub(r"(?m)^(package [^;]+;)", r"\1\n\nimport net.minecraft.world.item.equipment.ArmorType;", updated, count=1)
    updated = updated.replace("material.value().enchantmentValue()", "material.enchantmentValue()")
    updated = updated.replace("getMaterial().value().getDefense(getType())", "getMaterial().defense().getOrDefault(getType(), 0)")
    updated = updated.replace("getMaterial().value().toughness()", "getMaterial().toughness()")
    if updated != data:
        path.write_text(updated, encoding="utf-8")

migrate_file("main/java/mekanism/common/Mekanism.java", [
    ("import mekanism.common.registries.MekanismArmorMaterials;\n", ""),
    ("        MekanismArmorMaterials.ARMOR_MATERIALS.register(modEventBus);\n", ""),
])
migrate_file("main/java/mekanism/client/render/layer/MekanismArmorLayer.java", [
    ("import net.minecraft.world.item.ArmorItem;", "import mekanism.common.item.gear.MekanismArmorItem;"),
    ("item instanceof ArmorItem armorItem", "item instanceof MekanismArmorItem armorItem"),
])

# HDPE elytra is a normal item with the vanilla glider and equipment components.
migrate_file("main/java/mekanism/common/item/gear/ItemHDPEElytra.java", [
    ("import net.minecraft.world.item.ElytraItem;", "import net.minecraft.world.item.Item;\nimport net.minecraft.core.component.DataComponents;\nimport net.minecraft.world.item.equipment.Equippable;\nimport net.minecraft.world.item.equipment.EquipmentAssets;\nimport net.minecraft.util.Unit;"),
    ("extends ElytraItem", "extends Item"),
    ("super(properties);", "super(properties.component(DataComponents.GLIDER, Unit.INSTANCE)\n              .component(DataComponents.EQUIPPABLE, Equippable.builder(EquipmentSlot.CHEST).setAsset(EquipmentAssets.ELYTRA).build()));"),
])

# The vanilla dispenser owns equipment behavior rather than ArmorItem.
migrate_file("main/java/mekanism/common/content/gear/MekaSuitDispenseBehavior.java", [
    ("import net.minecraft.world.item.ArmorItem;", "import net.minecraft.core.dispenser.EquipmentDispenseItemBehavior;"),
    ("ArmorItem.dispenseArmor(source, stack)", "EquipmentDispenseItemBehavior.dispenseEquipment(source, stack)"),
])
print("Batch 21: component-backed armor material and equipment migration complete")


# Batch 22: server profile identity migration, including offline cached users.
migrate_file("main/java/mekanism/common/tile/TileEntitySecurityDesk.java", [
    ("import com.mojang.authlib.GameProfile;\n", "import net.minecraft.server.players.NameAndId;\n"),
    ("import net.minecraft.server.players.GameProfileCache;", "import net.minecraft.server.players.UserNameToIdResolver;"),
    ("GameProfileCache profileCache = server.getProfileCache();", "UserNameToIdResolver profileCache = server.services().nameToIdCache();"),
    ("Optional<GameProfile> gameProfile", "Optional<NameAndId> gameProfile"),
    ("GameProfile profile = gameProfile.get();", "NameAndId profile = gameProfile.get();"),
    ("frequency.addTrusted(profile.getId(), profile.getName());", "frequency.addTrusted(profile.id(), profile.name());"),
])
migrate_file("main/java/mekanism/common/util/MekanismUtils.java", [
    ("Optional<GameProfile> gp = ServerLifecycleHooks.getCurrentServer().getProfileCache().get(uuid);", "Optional<net.minecraft.server.players.NameAndId> gp = ServerLifecycleHooks.getCurrentServer().services().nameToIdCache().get(uuid);"),
    ("ret = gp.get().getName();", "ret = gp.get().name();"),
])

# Vanilla ingredient construction now uses item holders and HolderSets.
# Resolve tags through the registry, keeping them dynamic across tag reloads.
migrate_file("fabric/java/mekanism/neoshim/neoforge/common/crafting/SizedIngredient.java", [
    ("Ingredient.of(tag)", "Ingredient.of(net.minecraft.core.registries.BuiltInRegistries.ITEM.getOrThrow(tag))"),
])
migrate_file("api/java/mekanism/api/recipes/ingredients/creator/IItemStackIngredientCreator.java", [
    ("Ingredient.of(tag)", "Ingredient.of(net.minecraft.core.registries.BuiltInRegistries.ITEM.getOrThrow(tag))"),
    ("Ingredient.fromValues(tags.stream().map(Ingredient.TagValue::new))", "mekanism.neoshim.neoforge.common.crafting.CompoundIngredient.of(tags.stream().map(tag -> Ingredient.of(net.minecraft.core.registries.BuiltInRegistries.ITEM.getOrThrow(tag))).toList())"),
])
migrate_file("fabric/java/mekanism/fabric/compat/IngredientCodecs.java", [
    ("Ingredient.of(new ItemStack(holder))", "Ingredient.of(holder.value())"),
    ("TagKey.codec(Registries.ITEM).parse(ops, tag).map(Ingredient::of)", "TagKey.codec(Registries.ITEM).parse(ops, tag).map(key -> Ingredient.of(net.minecraft.core.registries.BuiltInRegistries.ITEM.getOrThrow(key)))"),
    ("Ingredient.CODEC_NONEMPTY", "Ingredient.CODEC"),
])
migrate_file("fabric/java/mekanism/neoshim/neoforge/common/crafting/CompoundIngredient.java", [
    ("Arrays.stream(child.getItems())", "child.items().map(ItemStack::new)"),
])

# World data for forced chunks: preserve the original NBT payload and file name.
# This data class does not require registry lookup to encode/decode.
migrate_file("fabric/java/mekanism/neoshim/neoforge/common/world/chunk/ForcedChunkStore.java", [
    ("import net.minecraft.world.level.saveddata.SavedData;", "import net.minecraft.world.level.saveddata.SavedData;\nimport net.minecraft.world.level.saveddata.SavedDataType;"),
    ("private static final SavedData.Factory<ForcedChunkStore> FACTORY = new SavedData.Factory<>(ForcedChunkStore::new, ForcedChunkStore::load, null);", "private static final SavedDataType<ForcedChunkStore> FACTORY = new SavedDataType<>(NAME, ForcedChunkStore::new,\n          CompoundTag.CODEC.xmap(ForcedChunkStore::load, store -> store.save(new CompoundTag())), null);"),
    ("computeIfAbsent(FACTORY, NAME)", "computeIfAbsent(FACTORY)"),
    ("private static ForcedChunkStore load(CompoundTag tag, HolderLookup.Provider provider)", "private static ForcedChunkStore load(CompoundTag tag)"),
    ("tag.getList(controllerId, Tag.TAG_COMPOUND)", "tag.getListOrEmpty(controllerId)"),
    ('ownerTag.getLong("pos")', 'ownerTag.getLong("pos").orElse(0L)'),
    ('ownerTag.getLongArray("chunks")', 'ownerTag.getLongArray("chunks").orElseGet(() -> new long[0])'),
    ('ownerTag.getLongArray("ticking")', 'ownerTag.getLongArray("ticking").orElseGet(() -> new long[0])'),
    ("    @Override\n    public CompoundTag save(CompoundTag tag, HolderLookup.Provider provider)", "    public CompoundTag save(CompoundTag tag)"),
    ("level.dimension().location()", "level.dimension().identifier()"),
])
print("Batch 22: server identity, ingredient constructors and forced-chunk persistence migrated")


# Batch 23: exact compiler-reported source lines from build 22.
# Only unambiguous renamed API calls and legacy NBT default behavior.
# Exact matching after earlier passes avoids touching unrelated methods.
BUILD22_FIXES = [
  [
    "main/java/mekanism/common/content/gear/mekatool/ModuleFarmingUnit.java",
    "offset = Vec3.atLowerCornerOf(side.getNormal()).scale(0.5);",
    "offset = Vec3.atLowerCornerOf(side.getUnitVec3i()).scale(0.5);"
  ],
  [
    "main/java/mekanism/common/recipe/lookup/cache/type/ItemInputCache.java",
    "for (ItemStack item : input.getItems()) {",
    "for (ItemStack item : input.items().map(ItemStack::new).toList()) {"
  ],
  [
    "main/java/mekanism/common/content/qio/QIOCraftingWindow.java",
    "for (ItemStack item : usedIngredient.getItems()) {",
    "for (ItemStack item : usedIngredient.items().map(ItemStack::new).toList()) {"
  ],
  [
    "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "for (String key : nbt.getAllKeys()) {",
    "for (String key : nbt.keySet()) {"
  ],
  [
    "main/java/mekanism/common/content/qio/QIOGlobalItemLookup.java",
    "for (String key : tag.getAllKeys()) {",
    "for (String key : tag.keySet()) {"
  ],
  [
    "main/java/mekanism/common/content/miner/MinerRegionCache.java",
    "this.plains = Suppliers.memoize(() -> level.registryAccess().registryOrThrow(Registries.BIOME).getHolderOrThrow(Biomes.PLAINS));",
    "this.plains = Suppliers.memoize(() -> level.registryAccess().lookupOrThrow(Registries.BIOME).getOrThrow(Biomes.PLAINS));"
  ],
  [
    "main/java/mekanism/common/util/text/OwnerDisplay.java",
    "name = player.getGameProfile().getName();",
    "name = player.getGameProfile().name();"
  ],
  [
    "main/java/mekanism/common/util/text/OwnerDisplay.java",
    "name = owner.getGameProfile().getName();",
    "name = owner.getGameProfile().name();"
  ],
  [
    "main/java/mekanism/common/registration/impl/DataSerializerDeferredRegister.java",
    "return register(name, Identifier.STREAM_CODEC.map(rl -> ResourceKey.create(registryName, rl), ResourceKey::location));",
    "return register(name, Identifier.STREAM_CODEC.map(rl -> ResourceKey.create(registryName, rl), ResourceKey::identifier));"
  ],
  [
    "main/java/mekanism/common/registries/MekanismRobitSkins.java",
    "Registry<RobitSkin> robitSkins = registryAccess.registryOrThrow(MekanismAPI.ROBIT_SKIN_REGISTRY_NAME);",
    "Registry<RobitSkin> robitSkins = registryAccess.lookupOrThrow(MekanismAPI.ROBIT_SKIN_REGISTRY_NAME);"
  ],
  [
    "main/java/mekanism/common/registries/MekanismRobitSkins.java",
    "return new SkinLookup(BASE, robitSkins.getOrThrow(BASE));",
    "return new SkinLookup(BASE, robitSkins.getValueOrThrow(BASE));"
  ],
  [
    "main/java/mekanism/common/entity/EntityRobit.java",
    "builder.define(OWNER_UUID, Mekanism.gameProfile.getId());",
    "builder.define(OWNER_UUID, Mekanism.gameProfile.id());"
  ],
  [
    "main/java/mekanism/common/entity/EntityRobit.java",
    "Registry<RobitSkin> robitSkins = level().registryAccess().registryOrThrow(MekanismAPI.ROBIT_SKIN_REGISTRY_NAME);",
    "Registry<RobitSkin> robitSkins = level().registryAccess().lookupOrThrow(MekanismAPI.ROBIT_SKIN_REGISTRY_NAME);"
  ],
  [
    "main/java/mekanism/common/entity/EntityRobit.java",
    "skin = robitSkins.getOrThrow(skinKey);",
    "skin = robitSkins.getValueOrThrow(skinKey);"
  ],
  [
    "main/java/mekanism/client/render/lib/Quad.java",
    "Vec3i normal = side.getNormal();",
    "Vec3i normal = side.getUnitVec3i();"
  ],
  [
    "main/java/mekanism/common/lib/math/Pos3D.java",
    "return translate(direction.getNormal().getX() * amount, direction.getNormal().getY() * amount, direction.getNormal().getZ() * amount);",
    "return translate(direction.getUnitVec3i().getX() * amount, direction.getUnitVec3i().getY() * amount, direction.getUnitVec3i().getZ() * amount);"
  ],
  [
    "main/java/mekanism/common/lib/radiation/Meltdown.java",
    "tag.getDouble(SerializationConstants.CHANCE),",
    "tag.getDouble(SerializationConstants.CHANCE).orElse(0D),"
  ],
  [
    "main/java/mekanism/common/tile/TileEntityPersonalBarrel.java",
    "Vec3i vec3i = state.getValue(BarrelBlock.FACING).getNormal();",
    "Vec3i vec3i = state.getValue(BarrelBlock.FACING).getUnitVec3i();"
  ],
  [
    "main/java/mekanism/common/Mekanism.java",
    "logger.info(\"Fake player readout: UUID = {}, name = {}\", gameProfile.getId(), gameProfile.getName());",
    "logger.info(\"Fake player readout: UUID = {}, name = {}\", gameProfile.id(), gameProfile.name());"
  ],
  [
    "main/java/mekanism/common/inventory/container/entity/robit/MainRobitContainer.java",
    ".registryOrThrow(MekanismAPI.ROBIT_SKIN_REGISTRY_NAME);",
    ".lookupOrThrow(MekanismAPI.ROBIT_SKIN_REGISTRY_NAME);"
  ],
  [
    "main/java/mekanism/common/world/GenHandler.java",
    "Registry<PlacedFeature> placedFeatures = registryAccess.registryOrThrow(Registries.PLACED_FEATURE);",
    "Registry<PlacedFeature> placedFeatures = registryAccess.lookupOrThrow(Registries.PLACED_FEATURE);"
  ],
  [
    "main/java/mekanism/client/render/RenderResizableCuboid.java",
    "Vec3 camPos = camera.getPosition();",
    "Vec3 camPos = camera.position();"
  ],
  [
    "main/java/mekanism/client/render/RenderTickHandler.java",
    "render.distance = camera.getPosition().distanceToSqr(renderPos);",
    "render.distance = camera.position().distanceToSqr(renderPos);"
  ],
  [
    "main/java/mekanism/client/render/RenderTickHandler.java",
    "boltRenderer.render(event.getPartialTick().getGameTimeDeltaPartialTick(false), event.getPoseStack(), renderer, event.getCamera().getPosition());",
    "boltRenderer.render(event.getPartialTick().getGameTimeDeltaPartialTick(false), event.getPoseStack(), renderer, event.getCamera().position());"
  ],
  [
    "main/java/mekanism/client/render/RenderTickHandler.java",
    "Vec3 renderView = info.getPosition();",
    "Vec3 renderView = info.position();"
  ],
  [
    "main/java/mekanism/client/render/RenderTickHandler.java",
    "Vec3 viewPosition = info.getPosition();",
    "Vec3 viewPosition = info.position();"
  ],
  [
    "main/java/mekanism/client/render/tileentity/MekanismTileEntityRenderer.java",
    "Vec3 projectedView = camera.getPosition();",
    "Vec3 projectedView = camera.position();"
  ],
  [
    "main/java/mekanism/client/render/tileentity/RenderIndustrialAlarm.java",
    "Vec3 offset = renderPos.subtract(camera.getPosition());",
    "Vec3 offset = renderPos.subtract(camera.position());"
  ],
  [
    "main/java/mekanism/client/render/tileentity/RenderEnergyCube.java",
    "Vec3 offset = renderPos.subtract(camera.getPosition());",
    "Vec3 offset = renderPos.subtract(camera.position());"
  ],
  [
    "main/java/mekanism/client/render/tileentity/RenderSPS.java",
    "start = start.add(Vec3.atLowerCornerOf(data.side.getNormal()).scale(0.5));",
    "start = start.add(Vec3.atLowerCornerOf(data.side.getUnitVec3i()).scale(0.5));"
  ],
  [
    "main/java/mekanism/client/render/lib/effect/BillboardingEffectRenderer.java",
    "Vec3 pos = effect.getPos(partialTick).subtract(camera.getPosition());",
    "Vec3 pos = effect.getPos(partialTick).subtract(camera.position());"
  ],
  [
    "main/java/mekanism/client/render/obj/TransmitterBakedModel.java",
    "Vector3f vecForDirection = Vec3.atLowerCornerOf(side.getNormal()).toVector3f();",
    "Vector3f vecForDirection = Vec3.atLowerCornerOf(side.getUnitVec3i()).toVector3f();"
  ],
  [
    "main/java/mekanism/client/particle/LaserParticle.java",
    "Vec3 view = renderInfo.getPosition();",
    "Vec3 view = renderInfo.position();"
  ],
  [
    "main/java/mekanism/client/recipe_viewer/recipe/BoilerRecipeViewerRecipe.java",
    "IngredientCreatorAccess.chemicalStack().fromHolder(MekanismAPI.CHEMICAL_REGISTRY.getHolderOrThrow(key), coolantAmount), water,",
    "IngredientCreatorAccess.chemicalStack().fromHolder(MekanismAPI.CHEMICAL_REGISTRY.getOrThrow(key), coolantAmount), water,"
  ],
  [
    "fabric/java/mekanism/fabric/datamaps/DataMapLoader.java",
    "for (String typeId : root.getAllKeys()) {",
    "for (String typeId : root.keySet()) {"
  ],
  [
    "fabric/java/mekanism/fabric/datamaps/DataMapLoader.java",
    "ResourceKey<?> key = ResourceKey.create(type.registryKey(), Identifier.parse(pair.getString(\"key\")));",
    "ResourceKey<?> key = ResourceKey.create(type.registryKey(), Identifier.parse(pair.getString(\"key\").orElse(\"\")));"
  ],
  [
    "fabric/java/mekanism/fabric/client/SmokeWorldDriver.java",
    "registries -> registries.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),",
    "registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),"
  ],
  [
    "fabric/java/mekanism/fabric/client/ScreenshotDriver.java",
    "registries -> registries.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),",
    "registries -> registries.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),"
  ],
  [
    "fabric/java/mekanism/fabric/compat/ConditionBridge.java",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.get(Identifier.fromNamespaceAndPath(\"neoforge\", \"mod_loaded\"));",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.getValue(Identifier.fromNamespaceAndPath(\"neoforge\", \"mod_loaded\"));"
  ],
  [
    "fabric/java/mekanism/fabric/compat/ConditionBridge.java",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.get(Identifier.fromNamespaceAndPath(\"neoforge\", \"not\"));",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.getValue(Identifier.fromNamespaceAndPath(\"neoforge\", \"not\"));"
  ],
  [
    "fabric/java/mekanism/fabric/compat/ConditionBridge.java",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.get(Identifier.fromNamespaceAndPath(\"neoforge\", \"and\"));",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.getValue(Identifier.fromNamespaceAndPath(\"neoforge\", \"and\"));"
  ],
  [
    "fabric/java/mekanism/fabric/compat/ConditionBridge.java",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.get(Identifier.fromNamespaceAndPath(\"neoforge\", \"or\"));",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.getValue(Identifier.fromNamespaceAndPath(\"neoforge\", \"or\"));"
  ],
  [
    "fabric/java/mekanism/fabric/compat/ConditionBridge.java",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.get(Identifier.fromNamespaceAndPath(\"neoforge\", \"item_exists\"));",
    "return NeoForgeRegistries.CONDITION_SERIALIZERS.getValue(Identifier.fromNamespaceAndPath(\"neoforge\", \"item_exists\"));"
  ],
  [
    "fabric/java/mekanism/fabric/compat/BiomeModifierBridge.java",
    "mekanism.neoshim.neoforge.registries.NeoForgeRegistries.BIOME_MODIFIER_SERIALIZERS.get(Identifier.parse(type));",
    "mekanism.neoshim.neoforge.registries.NeoForgeRegistries.BIOME_MODIFIER_SERIALIZERS.getValue(Identifier.parse(type));"
  ],
  [
    "fabric/java/mekanism/neoshim/neoforge/common/extensions/IIngredientExtension.java",
    "return self().getItems().length == 0;",
    "return self().items().findAny().isEmpty();"
  ],
  [
    "fabric/java/mekanism/neoshim/neoforge/common/extensions/IRegistryExtension.java",
    "return self().getResourceKey(element).map(ResourceKey::location).orElse(null);",
    "return self().getResourceKey(element).map(ResourceKey::identifier).orElse(null);"
  ],
  [
    "fabric/java/mekanism/neoshim/neoforge/common/crafting/IntersectionIngredient.java",
    "return Arrays.stream(children.getFirst().getItems()).filter(this::test);",
    "return children.getFirst().items().map(ItemStack::new).filter(this::test);"
  ],
  [
    "fabric/java/mekanism/neoshim/neoforge/common/crafting/DifferenceIngredient.java",
    "return Arrays.stream(base.getItems()).filter(stack -> !subtracted.test(stack));",
    "return base.items().map(ItemStack::new).filter(stack -> !subtracted.test(stack));"
  ],
  [
    "fabric/java/mekanism/neoshim/neoforge/common/world/chunk/ForcedChunkStore.java",
    "for (String controllerId : tag.getAllKeys()) {",
    "for (String controllerId : tag.keySet()) {"
  ]
]
for relative, old, new in BUILD22_FIXES:
    migrate_file(relative, [(old, new)])

# Render factory method references missed by the preceding batch.
for path in sorted(SRC.rglob("*.java")):
    data = path.read_text(encoding="utf-8")
    if "RenderType::entitySolid" not in data and "RenderType.entitySolid(" not in data:
        continue
    if "import net.minecraft.client.renderer.rendertype.RenderType;" not in data:
        continue
    migrated = data.replace("RenderType::entitySolid", "RenderTypes::entitySolid").replace("RenderType.entitySolid(", "RenderTypes.entitySolid(")
    if "import net.minecraft.client.renderer.rendertype.RenderTypes;" not in migrated:
        migrated = migrated.replace("import net.minecraft.client.renderer.rendertype.RenderType;", "import net.minecraft.client.renderer.rendertype.RenderType;\nimport net.minecraft.client.renderer.rendertype.RenderTypes;")
    path.write_text(migrated, encoding="utf-8")
print("Batch 23 complete: compiler-targeted registry, NBT, ingredients, identity and camera calls")


# Batch 24: persistent Mekanism data uses the 1.21.11 codec-based API.
# Existing subclasses retain the old NBT payload and registry-aware serialization.
saved_data = SRC / "main/java/mekanism/common/lib/MekanismSavedData.java"
saved_data.write_text("""package mekanism.common.lib;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;
import mekanism.common.Mekanism;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import mekanism.neoshim.neoforge.server.ServerLifecycleHooks;
import org.jetbrains.annotations.NotNull;

public abstract class MekanismSavedData extends SavedData {

    private static MinecraftServer cachedServer;
    private static final Map<String, SavedDataType<?>> TYPES = new HashMap<>();

    public abstract void load(@NotNull CompoundTag nbt, @NotNull HolderLookup.Provider provider);
    public abstract CompoundTag save(@NotNull CompoundTag nbt, @NotNull HolderLookup.Provider provider);

    @SuppressWarnings("unchecked")
    public static <DATA extends MekanismSavedData> DATA createSavedData(Supplier<DATA> createFunction, String name) {
        MinecraftServer server = ServerLifecycleHooks.getCurrentServer();
        if (server == null) {
            throw new IllegalStateException("Current server is null");
        }
        if (cachedServer != server) {
            TYPES.clear();
            cachedServer = server;
        }
        String id = Mekanism.MODID + "_" + name;
        SavedDataType<DATA> type = (SavedDataType<DATA>) TYPES.get(id);
        if (type == null) {
            HolderLookup.Provider provider = server.registryAccess();
            type = new SavedDataType<>(id, createFunction, CompoundTag.CODEC.xmap(tag -> {
                DATA handler = createFunction.get();
                handler.load(tag, provider);
                return handler;
            }, handler -> handler.save(new CompoundTag(), provider)), null);
            TYPES.put(id, type);
        }
        return server.overworld().getDataStorage().computeIfAbsent(type);
    }

    public static void clearSavedDataTypes(MinecraftServer server) {
        if (cachedServer == server) {
            TYPES.clear();
            cachedServer = null;
        }
    }
}
""", encoding="utf-8")

# Adapt profile cache accessor used by the NeoForge compatibility layer.
migrate_file("fabric/java/mekanism/neoshim/neoforge/common/UsernameCache.java", [
    ("server.getProfileCache().get(uuid).map(com.mojang.authlib.GameProfile::getName)", "server.services().nameToIdCache().get(uuid).map(net.minecraft.server.players.NameAndId::name)"),
])

# Remove legacy registry and key API references in the recipe and resource code.
# The new methods are used only on explicit registry or resource key expressions.
for path in sorted(SRC.rglob("*.java")):
    data = path.read_text(encoding="utf-8")
    migrated = data.replace("ResourceKey::location", "ResourceKey::identifier")
    migrated = migrated.replace("Mekanism.gameProfile.getId()", "Mekanism.gameProfile.id()")
    migrated = migrated.replace("Mekanism.gameProfile.getName()", "Mekanism.gameProfile.name()")
    migrated = migrated.replace(".getGameProfile().getName()", ".getGameProfile().name()")
    if migrated != data:
        path.write_text(migrated, encoding="utf-8")
print("Batch 24: codec-backed saved data and identity API migration complete")


# Batch 25: ownerless vanilla chunk tickets. Mekanism retains ownership in
# ForcedChunkStore; a ticket is removed only when its last owner releases it.
controller = SRC / "fabric/java/mekanism/neoshim/neoforge/common/world/chunk/TicketController.java"
controller.write_text("""package mekanism.neoshim.neoforge.common.world.chunk;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import org.jetbrains.annotations.Nullable;

public record TicketController(Identifier id, @Nullable LoadingValidationCallback callback) {
    static final Map<Identifier, TicketController> CONTROLLERS = new ConcurrentHashMap<>();
    private static TicketType loadingTicket;
    private static TicketType tickingTicket;
    private static TicketType robitTicket;

    public static void registerTicketTypes() {
        if (loadingTicket != null) return;
        loadingTicket = register("forced_loading", TicketType.NO_TIMEOUT,
              TicketType.FLAG_LOADING | TicketType.FLAG_KEEP_DIMENSION_ACTIVE);
        tickingTicket = register("forced_ticking", TicketType.NO_TIMEOUT,
              TicketType.FLAG_LOADING | TicketType.FLAG_SIMULATION | TicketType.FLAG_KEEP_DIMENSION_ACTIVE);
        robitTicket = register("robit_unload", 20,
              TicketType.FLAG_LOADING | TicketType.FLAG_SIMULATION | TicketType.FLAG_CAN_EXPIRE_IF_UNLOADED);
    }

    private static TicketType register(String name, long timeout, int flags) {
        return Registry.register(BuiltInRegistries.TICKET_TYPE,
              Identifier.fromNamespaceAndPath("mekanism", name), new TicketType(timeout, flags));
    }

    public static TicketType robitTicket() {
        if (robitTicket == null) throw new IllegalStateException("Mekanism ticket types are not registered");
        return robitTicket;
    }

    public TicketController {
        CONTROLLERS.put(id, this);
    }

    public TicketController(Identifier id) {
        this(id, null);
    }

    public boolean forceChunk(ServerLevel level, BlockPos owner, int chunkX, int chunkZ, boolean add, boolean ticking) {
        ChunkPos pos = new ChunkPos(chunkX, chunkZ);
        TicketType ticket = ticking ? tickingTicket : loadingTicket;
        if (ticket == null) throw new IllegalStateException("Mekanism ticket types are not registered");
        ForcedChunkStore store = ForcedChunkStore.get(level);
        store.update(id, owner, pos.toLong(), add, ticking);
        // Radius zero targets the requested chunk, not an unintended larger area.
        if (add) {
            level.getChunkSource().addTicketWithRadius(ticket, pos, 0);
        } else if (!store.hasOwner(pos.toLong(), ticking)) {
            level.getChunkSource().removeTicketWithRadius(ticket, pos, 0);
        }
        return true;
    }

    public boolean forceChunk(ServerLevel level, net.minecraft.world.entity.Entity owner, int chunkX, int chunkZ, boolean add, boolean ticking) {
        return forceChunk(level, owner.blockPosition(), chunkX, chunkZ, add, ticking);
    }
}
""", encoding="utf-8")

migrate_file("fabric/java/mekanism/neoshim/neoforge/common/world/chunk/ForcedChunkStore.java", [
    ("    /** Re-adds every saved ticket, then lets each controller validate its own. */", """    boolean hasOwner(long chunk, boolean ticking) {
        for (Map<BlockPos, TicketSet> owners : blockTickets.values()) {
            for (TicketSet set : owners.values()) {
                if ((ticking ? set.ticking() : set.nonTicking()).contains(chunk)) {
                    return true;
                }
            }
        }
        return false;
    }

    /** Re-adds every saved ticket, then lets each controller validate its own. */"""),
])
migrate_file("fabric/java/mekanism/fabric/MekanismFabric.java", [
    ("        IngredientCodecs.registerNeoForgeIngredientTypes();", "        IngredientCodecs.registerNeoForgeIngredientTypes();\n        mekanism.neoshim.neoforge.common.world.chunk.TicketController.registerTicketTypes();"),
])
migrate_file("main/java/mekanism/common/entity/EntityRobit.java", [
    ('    private static final TicketType<Integer> ROBIT_CHUNK_UNLOAD = TicketType.create("robit_chunk_unload", Integer::compareTo, SharedConstants.TICKS_PER_SECOND);', ''),
    ('addRegionTicket(ROBIT_CHUNK_UNLOAD, new ChunkPos(blockPosition()), 2, getId())', 'addTicketWithRadius(mekanism.neoshim.neoforge.common.world.chunk.TicketController.robitTicket(), new ChunkPos(blockPosition()), 2)'),
])
print("Batch 25: registered ticket types and shared ownership-aware chunk loading")


# Batch 26: the old item sub-predicate registry became the general
# data component predicate registry. Preserve the original item-specific tests.
for path in sorted(SRC.rglob("*.java")):
    data = path.read_text(encoding="utf-8")
    migrated = data.replace("net.minecraft.advancements.criterion.ItemSubPredicate", "net.minecraft.core.component.predicates.DataComponentPredicate")
    migrated = re.sub(r"\bItemSubPredicate\b", "DataComponentPredicate", migrated)
    migrated = migrated.replace("Registries.ITEM_SUB_PREDICATE_TYPE", "Registries.DATA_COMPONENT_PREDICATE_TYPE")
    migrated = migrated.replace("new DataComponentPredicate.Type<>(", "new DataComponentPredicate.ConcreteType<>(")
    migrated = migrated.replace("Codec.unit(INSTANCE)", "com.mojang.serialization.MapCodec.unit(INSTANCE).codec()") if path.name == "FullCanteenItemPredicate.java" else migrated
    if path.name in {"FullCanteenItemPredicate.java", "MaxedModuleContainerItemPredicate.java"}:
        migrated = migrated.replace("public boolean matches(@NotNull ItemStack stack) {", """public boolean matches(@NotNull net.minecraft.core.component.DataComponentGetter components) {
        if (!(components instanceof ItemStack stack)) {
            return false;
        }""")
    if migrated != data:
        path.write_text(migrated, encoding="utf-8")

# Use the public item-holder stream; do not expose removed private Ingredient.Value.
migrate_file("fabric/java/mekanism/neoshim/neoforge/common/extensions/IIngredientExtension.java", [
    ("""    default Ingredient.Value[] getValues() {
        return self().values;
    }
""", ""),
])
migrate_file("fabric/java/mekanism/neoshim/neoforge/common/extensions/IItemExtension.java", [
    ("stack.getItem() instanceof net.minecraft.world.item.ArmorItem", "stack.has(DataComponents.EQUIPPABLE) && stack.get(DataComponents.EQUIPPABLE).slot().isArmor()"),
])

# The old translucent cull sheet used the block texture atlas.
# Use the modern culling render type with that same atlas, not the separate item atlas.
for path in sorted(SRC.rglob("*.java")):
    data = path.read_text(encoding="utf-8")
    migrated = data.replace("Sheets.translucentCullBlockSheet()", "net.minecraft.client.renderer.rendertype.RenderTypes.itemEntityTranslucentCull(net.minecraft.client.renderer.texture.TextureAtlas.LOCATION_BLOCKS)")
    if migrated != data:
        path.write_text(migrated, encoding="utf-8")
print("Batch 26: component predicate registry, ingredient extension and block atlas render calls migrated")


# Batch 27: replace legacy immediate-mode GUI drawing with vanilla queued GUI
# rendering. Preserve texture cropping, tiling, nine-slice dimensions and tint.
gui_utils = SRC / "main/java/mekanism/client/gui/GuiUtils.java"
data = gui_utils.read_text(encoding="utf-8")
for old_import in ("BufferBuilder", "BufferUploader", "DefaultVertexFormat", "Tesselator"):
    data = data.replace("import com.mojang.blaze3d.vertex." + old_import + ";\n", "")
data = data.replace("import com.mojang.blaze3d.vertex.VertexFormat.Mode;\n", "")
data = data.replace("import com.mojang.blaze3d.systems.RenderSystem;\n", "")
data = data.replace("import net.minecraft.client.renderer.GameRenderer;\n", "")
data = data.replace("import net.minecraft.client.renderer.LightTexture;\n", "")
data = data.replace("import net.minecraft.util.profiling.ProfilerFiller;\n", "")
data = data.replace("import net.minecraft.client.renderer.rendertype.RenderType;", "import com.mojang.blaze3d.pipeline.RenderPipeline;\nimport net.minecraft.client.renderer.RenderPipelines;")
data = data.replace("RenderType renderType", "RenderPipeline renderType")
data = data.replace("        RenderSystem.setShader(GameRenderer::getPositionTexShader);\n        RenderSystem.setShaderTexture(0, sprite.atlasLocation());\n", "")
start = data.index("        if (blend) {\n            RenderSystem.enableBlend();")
end = data.index("        for (int xTile", start)
data = data[:start] + data[end:]
start = data.index("                vertexBuffer.addVertex(matrix4f, x, y + textureHeight, zLevel)")
end = data.index("\n            }", start)
data = data[:start] + """                guiGraphics.blit(sprite.atlasLocation(), x, y + maskTop, shiftedX, y + textureHeight,
                      uLocalMin, uLocalMax, vLocalMin, vLocalMax);""" + data[end:]
data = data.replace("""        BufferUploader.drawWithShader(vertexBuffer.buildOrThrow());
        if (blend) {
            RenderSystem.disableBlend();
        }
""", "")
data = data.replace("return drawStringNoFlush(graphics, graphics.pose().last().pose(), font, component, x, y, color, drawShadow);",
                    "graphics.drawString(font, component, Math.round(x), Math.round(y), color, drawShadow);\n        return Math.round(x) + font.width(component);")
start = data.index("        //Copy of GuiGraphics#drawString")
end = data.index("\n    }", start)
data = data[:start] + """        org.joml.Matrix3x2fStack pose = graphics.pose();
        pose.pushMatrix();
        try {
            pose.set(matrix.m00(), matrix.m01(), matrix.m10(), matrix.m11(), matrix.m30(), matrix.m31());
            return drawStringNoFlush(graphics, font, component, x, y, color, drawShadow);
        } finally {
            pose.popMatrix();
        }""" + data[end:]
start = data.index('        ProfilerFiller profiler = Minecraft.getInstance().getProfiler();')
end = data.index("        int cornerWidth", start)
data = data[:start] + data[end:]
data = data.replace("blit(buffer, matrix4f,", "blit(guiGraphics, texture,")
data = data.replace("blitRepeating(buffer, matrix4f,", "blitRepeating(guiGraphics, texture,")
start = data.index('        profiler.pop();', data.index("        int cornerWidth"))
end = data.index("\n    }", start)
data = data[:start] + data[end:]
data = data.replace("private static void blit(BufferBuilder bufferbuilder, Matrix4f matrix4f,", "private static void blit(GuiGraphics graphics, Identifier texture,")
start = data.index("        bufferbuilder.addVertex(")
end = data.index("\n    }", start)
data = data[:start] + """        if (pWidth > 0 && pHeight > 0) {
            graphics.blit(RenderPipelines.GUI_TEXTURED, texture, pX, pY, pUOffset, pVOffset, pWidth, pHeight, pTextureWidth, pTextureHeight);
        }""" + data[end:]
data = data.replace("private static void blitRepeating(BufferBuilder bufferbuilder, Matrix4f matrix4f,", "private static void blitRepeating(GuiGraphics graphics, Identifier texture,")
data = data.replace("blit(bufferbuilder, matrix4f,", "blit(graphics, texture,")
data = data.replace("        int i = pX;", "        if (pWidth <= 0 || pHeight <= 0 || pSourceWidth <= 0 || pSourceHeight <= 0) return;\n        int i = pX;")
data = data.replace("PoseStack pose = guiGraphics.pose();", "org.joml.Matrix3x2fStack pose = guiGraphics.pose();")
data = data.replace("pose.pushPose()", "pose.pushMatrix()").replace("pose.popPose()", "pose.popMatrix()")
data = data.replace("pose.translate(xAxis, yAxis, 0)", "pose.translate(xAxis, yAxis)").replace("pose.scale(scale, scale, scale)", "pose.scale(scale, scale)")
data = data.replace("pose.translate(0, 0, -25);", "guiGraphics.nextStratum();")
gui_utils.write_text(data, encoding="utf-8")

# Parse arguments at top-level commas to preserve nested expressions.
def split_gui_args(source, start):
    args = []
    begin = start
    depth = 0
    quote = None
    escape = False
    for index in range(start, len(source)):
        ch = source[index]
        if quote:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            if depth == 0:
                if ch != ")":
                    return None
                args.append(source[begin:index].strip())
                return args, index
            depth -= 1
        elif ch == "," and depth == 0:
            args.append(source[begin:index].strip())
            begin = index + 1
    return None

changed = 0
blits = 0
matrix_files = 0
for path in sorted(SRC.rglob("*.java")):
    data = path.read_text(encoding="utf-8")
    if "GuiGraphics" not in data:
        continue
    migrated = data
    # Legacy 11-argument blit: texture,x,y,dstW,dstH,u,v,srcW,srcH,texW,texH.
    # Modern API moves UV before destination size and requires a render pipeline.
    for match in reversed(list(re.finditer(r"\b(?:guiGraphics|graphics)\.blit\(", migrated))):
        result = split_gui_args(migrated, match.end())
        if result is None:
            continue
        args, end = result
        if len(args) == 11 and "RenderPipeline" not in args[0]:
            new = ["net.minecraft.client.renderer.RenderPipelines.GUI_TEXTURED", args[0], args[1], args[2], args[5], args[6], args[3], args[4], *args[7:]]
            migrated = migrated[:match.end()] + ", ".join(new) + migrated[end:]
            blits += 1
    migrated = migrated.replace("RenderType.guiOverlay()", "net.minecraft.client.renderer.RenderPipelines.GUI")
    # Convert only files whose pose variable is exclusively a GUI pose.
    # Keep real 3D PoseStacks and complex rotations for separate migration.
    if path != gui_utils and re.search(r"PoseStack pose = (?:guiGraphics|graphics)\.pose\(\);", migrated):
        if not re.search(r"PoseStack pose\s*[,)]|PoseStack pose = (?!guiGraphics\.pose|graphics\.pose|prepTextScale)", migrated) and not re.search(r"\bpose\.(?:mulPose|last|rotateAround|setIdentity)\(", migrated):
            candidate = re.sub(r"PoseStack pose = ((?:guiGraphics|graphics)\.pose\(\));", r"org.joml.Matrix3x2fStack pose = \1;", migrated)
            candidate = candidate.replace("pose.pushPose()", "pose.pushMatrix()").replace("pose.popPose()", "pose.popMatrix()")
            candidate = re.sub(r"\bpose\.translate\(([^,\n]+), ([^,\n]+), 0\);", r"pose.translate((float) (\1), (float) (\2));", candidate)
            candidate = re.sub(r"\bpose\.scale\(([^,\n]+), ([^,\n]+), [^,\n]+\);", r"pose.scale((float) (\1), (float) (\2));", candidate)
            # Depth changes require explicit GUI layers; avoid guessing order or
            # changing real depth transforms. Only migrate fully 2D callers.
            if not re.search(r"\bpose\.translate\([^,\n]+,[^,\n]+,[^,\n]+\)", candidate):
                migrated = candidate
                matrix_files += 1
    if migrated != data:
        path.write_text(migrated, encoding="utf-8")
        changed += 1
print(f"Batch 27: queued GUI rendering, {blits} texture calls, {matrix_files} 2D matrix files, {changed} additional files")
