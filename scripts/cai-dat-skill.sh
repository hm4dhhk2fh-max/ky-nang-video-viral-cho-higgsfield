#!/usr/bin/env bash
# Cài các skill điện ảnh AI đã chọn lọc vào ~/.claude/skills (tải bản gốc từ GitHub).
# Xem CONG-CU.md để biết giấy phép từng skill. smixs/visual-skills là CC BY 4.0: giữ ghi công tác giả.
set -euo pipefail
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
mkdir -p "$DEST"

clone() { git clone --depth 1 --quiet "https://github.com/$1.git" "$TMP/$2"; }

echo "→ higgsfield-viral-realism (repo này)"
rm -rf "$DEST/higgsfield-viral-realism"; cp -r "$REPO_DIR/higgsfield-viral-realism" "$DEST/"

echo "→ smixs/visual-skills (CC BY 4.0, Serge Shima)"
clone smixs/visual-skills smixs
for k in video image; do
  rm -rf "$DEST/smixs-$k-director"; cp -r "$TMP/smixs/$k" "$DEST/smixs-$k-director"
  cp "$TMP/smixs/LICENSE" "$TMP/smixs/NOTICE" "$DEST/smixs-$k-director/" 2>/dev/null || true
  sed -i.bak "0,/^name: $k\$/s//name: smixs-$k-director/" "$DEST/smixs-$k-director/SKILL.md" && rm -f "$DEST/smixs-$k-director/SKILL.md.bak"
done

echo "→ OSideMedia/higgsfield-ai-prompt-skill (MIT)"
clone OSideMedia/higgsfield-ai-prompt-skill osm
rm -rf "$DEST/higgsfield" "$TMP/osm/.git"; cp -r "$TMP/osm" "$DEST/higgsfield"

echo "→ LearnPrompt/awesome-seedance (MIT)"
clone LearnPrompt/awesome-seedance ls
for k in seedance-production-workflow seedance-epic-fantasy-scifi seedance-prompt-library \
         seedance-storyboard-grid-to-video seedance-retro-dv-home-video; do
  rm -rf "$DEST/$k"; cp -r "$TMP/ls/agents/skills/$k" "$DEST/$k"
done

echo "→ dexhunter/seedance2-skill (MIT)"
clone dexhunter/seedance2-skill dex
rm -rf "$DEST/seedance2-dexhunter"; mkdir -p "$DEST/seedance2-dexhunter"
cp "$TMP/dex/SKILL.md" "$TMP/dex/LICENSE" "$DEST/seedance2-dexhunter/"

echo "Xong. Skill đã cài tại: $DEST"
ls "$DEST"
