#!/usr/bin/env bash
# Dumps the PUBLIC signatures of the real Minecraft 1.21.11 (Mojang names) and Fabric API classes
# the port needs, so the model / rendering bridge can be rewritten against the real API instead of guesses.
# Run from the repository root:  bash .github/scripts/dump_api.sh port/api-dump
set -uo pipefail

OUT="${1:-port/api-dump}"
mkdir -p "$OUT"

if ! command -v javap >/dev/null 2>&1; then
  echo "javap not found" | tee "$OUT/ERROR.txt"
  exit 0
fi

# ---- 1. locate jars (Loom caches first, so remapped/Mojang-named jars win on the classpath) ----
ROOTS=("$HOME/.gradle" "port/.gradle" "port/build" ".gradle")
mapfile -t ALL_JARS < <(
  for r in "${ROOTS[@]}"; do
    [ -d "$r" ] && find "$r" -type f -name '*.jar' \
      ! -name '*-sources.jar' ! -name '*-javadoc.jar' 2>/dev/null
  done | awk '{ p = ($0 ~ /loom/) ? 0 : 1; print p "\t" $0 }' | sort -u | cut -f2-
)

pick() { # pick <regex on file path>
  printf '%s\n' "${ALL_JARS[@]}" | grep -E "$1" || true
}

# Pick the Minecraft jar by CONTENT, not by name: the Mojang-named jar contains net/minecraft/world/item/ItemStack.class,
# the intermediary one only class_NNNN. (Loom keeps both under ~/.gradle/caches/fabric-loom.)
is_named_mc() { unzip -Z1 "$1" 2>/dev/null | grep -qx 'net/minecraft/world/item/ItemStack.class'; }
MC_JARS=""
while IFS= read -r j; do
  [ -z "$j" ] && continue
  case "$(basename "$j")" in *jei*|*mezz*|fabric-api*) continue ;; esac
  if is_named_mc "$j"; then MC_JARS+="$j"$'\n'; fi
done < <(printf '%s\n' "${ALL_JARS[@]}" | grep -iE 'loom|minecraft' | grep -viE 'fabric-api|remapped_mods')
MC_JARS=$(printf '%s' "$MC_JARS" | grep -v '^$' | sort -u)
printf '%s\n' "${ALL_JARS[@]}" | grep -iE 'loom|minecraft' > "$OUT/loom-jar-candidates.txt"
# Fallback: nothing matched under loom/minecraft paths -> look at every jar (slower, but only runs when needed)
if [ -z "$MC_JARS" ]; then
  while IFS= read -r j; do
    [ -z "$j" ] && continue
    if is_named_mc "$j"; then MC_JARS+="$j"$'\n'; fi
  done < <(printf '%s\n' "${ALL_JARS[@]}")
  MC_JARS=$(printf '%s' "$MC_JARS" | grep -v '^$' | sort -u)
  echo "(fallback scan used)" >> "$OUT/loom-jar-candidates.txt"
fi
FAPI_JARS=$(printf '%s\n' "${ALL_JARS[@]}" | awk -F/ '{ n=$NF; if (n ~ /^fabric-(renderer-api-v1|model-loading-api-v1|rendering-v1|block-view-api-v2)/) print $0 }')

{
  echo "== Minecraft jars =="; echo "$MC_JARS"
  echo; echo "== Fabric API jars =="; echo "$FAPI_JARS"
  echo; echo "== all jars: ${#ALL_JARS[@]} =="
} > "$OUT/MANIFEST.txt"

CP=$(printf '%s\n%s\n' "$MC_JARS" "$FAPI_JARS" | grep -v '^$' | paste -sd: -)
[ -z "$MC_JARS" ] && echo "!! NO Mojang-named Minecraft jar found - see loom-jar-candidates.txt" >> "$OUT/MANIFEST.txt"
if [ -z "$CP" ]; then
  echo "no jars found, see MANIFEST" >> "$OUT/MANIFEST.txt"
  printf '%s\n' "${ALL_JARS[@]}" > "$OUT/ALL_JARS.txt"
  exit 0
fi

# ---- 2. class listing ----
classes_in() { # classes_in <jar list> <regex on internal path, without .class>
  local jars="$1" re="$2" j
  while IFS= read -r j; do
    [ -z "$j" ] && continue
    unzip -Z1 "$j" 2>/dev/null | grep -E '\.class$' | sed 's#\.class$##' | grep -E "$re" | grep -vE 'package-info|module-info'
  done <<< "$jars" | sort -u | sed 's#/#.#g'
}

dump() { # dump <outfile> <jar list> <regex>
  local file="$1" jars="$2" re="$3"
  classes_in "$jars" "$re" > "$OUT/$file.classes.txt"
  # xargs batches the class names so the argument list never gets too long
  xargs -r -n 150 javap -public -cp "$CP" < "$OUT/$file.classes.txt" > "$OUT/$file.txt" 2> "$OUT/$file.err.txt" || true
}

# ---- 3. Minecraft: model / item / block rendering (Stage B) ----
dump mc-models           "$MC_JARS" '^net/minecraft/client/resources/model/'
dump mc-block-model      "$MC_JARS" '^net/minecraft/client/renderer/block/'
dump mc-item-render      "$MC_JARS" '^net/minecraft/client/renderer/item/'
dump mc-special-render   "$MC_JARS" '^net/minecraft/client/renderer/special/'
dump mc-blockentity      "$MC_JARS" '^net/minecraft/client/renderer/blockentity/'
dump mc-model-parts      "$MC_JARS" '^net/minecraft/client/model/'
dump mc-render-state     "$MC_JARS" '^net/minecraft/client/renderer/state/'
dump mc-item-misc        "$MC_JARS" '^net/minecraft/(world/item/(ItemStack|Item|ItemDisplayContext)|client/color/item/|client/data/models/)'

# ---- 4. Minecraft: render types / pipelines / GUI / particles (Stage C) ----
dump mc-rendertype       "$MC_JARS" '^net/minecraft/client/renderer/(rendertype|fog|texture)/'
dump mc-renderer-top     "$MC_JARS" '^net/minecraft/client/renderer/[^/]+$'
dump mc-blaze3d          "$MC_JARS" '^com/mojang/blaze3d/'
dump mc-gui              "$MC_JARS" '^net/minecraft/client/gui/(GuiGraphics|Gui|render/|screens/inventory/AbstractContainerScreen)'
dump mc-particle         "$MC_JARS" '^net/minecraft/client/particle/'
dump mc-entity-render    "$MC_JARS" '^net/minecraft/client/renderer/entity/'

# ---- 5. Fabric API ----
dump fapi-renderer       "$FAPI_JARS" '^net/fabricmc/fabric/api/renderer/'
dump fapi-model-loading  "$FAPI_JARS" '^net/fabricmc/fabric/api/client/model/'
dump fapi-rendering      "$FAPI_JARS" '^net/fabricmc/fabric/api/client/rendering/'
dump fapi-blockview      "$FAPI_JARS" '^net/fabricmc/fabric/api/blockview/'

# ---- 6. Which of the OLD classes still exist? (answers "removed or just moved?") ----
for old in BakedModel ItemOverrides ModelResourceLocation BlockEntityWithoutLevelRenderer ItemColor ItemColors ModelBakery ModelManager \
           BlockModel ItemModel BlockStateModel BlockModelPart UnbakedModel ModelBaker ModelState BakedQuad QuadCollection \
           ItemTransforms ItemModelGenerator BlockModelShaper ItemModelResolver ItemStackRenderState ArmorItem LayeredDraw FogShape \
           ShaderInstance RenderStateShard RenderType RenderPipelines GlStateManager; do
  echo "--- $old"
  classes_in "$MC_JARS" "/${old}\$" | head -5
done > "$OUT/old-class-locations.txt"

du -sh "$OUT" >> "$OUT/MANIFEST.txt" 2>/dev/null || true
echo "done" >> "$OUT/MANIFEST.txt"
