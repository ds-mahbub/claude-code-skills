#!/usr/bin/env bash
# claude-code-skills installer: checks or installs the Claude Code setup described in PLAYBOOK.md.
#   ./install.sh --check   report status only, change nothing
#   ./install.sh           install what is missing
#   ./install.sh --force   also replace installed copies that differ from the pinned versions
#   ./install.sh --quant   also install the optional quant/trading rules
# Replaced rule files are kept as <file>.bak. Works on macOS and Linux (Windows: use WSL).
set -euo pipefail

# ---- Pinned, reviewed versions (keep PLAYBOOK.md section 10 in sync) ----
ECC_MARKETPLACE="affaan-m/ECC"
ECC_REPO="https://github.com/affaan-m/ECC.git"
ECC_SHA="c05b2d6614f62f6db0047669aa4eefb223d478f9" # commit of tag v2.2.3 (plugin and rule packs)
ECC_VERSION="2.2.3"
ECC_RULE_PACKS="${ECC_RULE_PACKS:-common python typescript}"
GRAPHIFY_SPEC="graphifyy[leiden,pdf,sql]==0.9.133"
DESIGN_MD_REPO="https://github.com/VoltAgent/awesome-design-md.git"
DESIGN_MD_SHA="fcc70284932276d085f01ef9f83edde90b1258cb"
IMPECCABLE_REPO="https://github.com/pbakaus/impeccable.git"
IMPECCABLE_SHA="d2467a4db581015a38ace64c73ed188ce4e1fd00" # 4.13.20 (tag cli-v4.13.20)
TASTE_REPO="https://github.com/Leonxlnx/taste-skill.git"
TASTE_SHA="952435f63acece7d2fcb4b4d3c1786c1c43603e0" # 2.5.1
VERCEL_REPO="https://github.com/vercel-labs/agent-skills.git"
VERCEL_SHA="18e8440f8e9eebe072fe1617bf19af957e942a97" # web-design-guidelines 1.1.0
PLAYWRIGHT_MCP="@playwright/mcp@0.0.88"

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
CLAUDE_DIR="$HOME/.claude"
CHECK=0
FORCE=0
QUANT=0
ISSUES=0

for arg in "$@"; do
  case "$arg" in
    --check) CHECK=1 ;;
    --force) FORCE=1 ;;
    --quant) QUANT=1 ;;
    -h | --help) sed -n '2,7p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg (see --help)" >&2; exit 2 ;;
  esac
done

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

ok() { printf '  ok       %s\n' "$1"; }
done_() { printf '  done     %s\n' "$1"; }
skip() { printf '  skip     %s\n' "$1"; }
missing() { printf '  MISSING  %s\n' "$1"; ISSUES=$((ISSUES + 1)); }
differs() { printf '  DIFFERS  %s\n' "$1"; ISSUES=$((ISSUES + 1)); }
replace_allowed() { [ "$CHECK" -eq 0 ] && [ "$FORCE" -eq 1 ]; }

# Shallow, sparse fetch of <subpath> at a pinned commit; prints the local path.
fetch_pinned() { # <repo-url> <sha> <subpath>
  local dir="$TMP/$2"
  if [ ! -d "$dir" ]; then
    git -c init.defaultBranch=main init -q "$dir"
    git -C "$dir" sparse-checkout set "$3"
    git -C "$dir" fetch -q --depth 1 --filter=blob:none "$1" "$2"
    git -C "$dir" checkout -q FETCH_HEAD
  fi
  printf '%s\n' "$dir/$3"
}

find_claude() {
  if command -v claude >/dev/null 2>&1; then
    command -v claude
    return 0
  fi
  local c found=""
  for c in "$HOME"/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude \
    "$HOME"/.vscode-server/extensions/anthropic.claude-code-*/resources/native-binary/claude \
    "$HOME"/.cursor/extensions/anthropic.claude-code-*/resources/native-binary/claude \
    "$HOME"/.claude/local/claude; do
    if [ -x "$c" ]; then found="$c"; fi
  done
  if [ -n "$found" ]; then printf '%s\n' "$found"; fi
}

check_tools() {
  local t
  for t in git node npx uv; do
    if command -v "$t" >/dev/null 2>&1; then ok "$t"; else missing "$t (install it from its official site, then re-run)"; fi
  done
  if [ -n "$CLAUDE_BIN" ]; then ok "claude CLI ($CLAUDE_BIN)"; else missing "claude CLI (install Claude Code, then re-run)"; fi
}

install_rule() { # <file>
  local src="$REPO_DIR/rules/$1" dest="$CLAUDE_DIR/rules/$1"
  if [ ! -f "$dest" ]; then
    if [ "$CHECK" -eq 1 ]; then
      missing "rule $1"
    else
      mkdir -p "$CLAUDE_DIR/rules" && cp "$src" "$dest" && done_ "rule $1"
    fi
  elif cmp -s "$src" "$dest"; then
    ok "rule $1"
  elif replace_allowed; then
    cp "$dest" "$dest.bak" && cp "$src" "$dest" && done_ "rule $1 (previous copy kept as $1.bak)"
  else
    differs "rule $1 (see: diff -u $dest $src; --force replaces it)"
  fi
}

install_rules() {
  install_rule karpathy.md
  install_rule frontend.md
  install_rule local-first.md
  if [ "$QUANT" -eq 1 ] || [ -f "$CLAUDE_DIR/rules/quant-trading.md" ]; then
    install_rule quant-trading.md
  else
    skip "rule quant-trading.md (optional: --quant installs it)"
  fi
}

install_local_skill() { # <name>: a skill shipped in this repo
  local src="$REPO_DIR/skills/$1" dest="$CLAUDE_DIR/skills/$1"
  if [ ! -d "$dest" ]; then
    if [ "$CHECK" -eq 1 ]; then
      missing "skill $1"
    else
      mkdir -p "$CLAUDE_DIR/skills" && cp -R "$src" "$dest" && done_ "skill $1"
    fi
  elif diff -rq "$src" "$dest" >/dev/null 2>&1; then
    ok "skill $1"
  elif replace_allowed; then
    rm -rf "$dest" && cp -R "$src" "$dest" && done_ "skill $1 (updated)"
  else
    differs "skill $1 (see: diff -ru $dest $src; --force replaces it)"
  fi
}

install_ecc() {
  local listing version
  if [ -z "$CLAUDE_BIN" ]; then
    missing "ECC plugin (needs the claude CLI)"
  elif listing="$("$CLAUDE_BIN" plugin list 2>/dev/null | grep -A3 "ecc@ecc")"; then
    version="$(printf '%s\n' "$listing" | sed -n 's/.*Version: *//p' | head -n 1)"
    if [ "$version" = "$ECC_VERSION" ]; then
      ok "ECC plugin $version"
    else
      differs "ECC plugin is ${version:-unknown}, pinned $ECC_VERSION (update it from /plugin in Claude Code)"
    fi
  elif [ "$CHECK" -eq 1 ]; then
    missing "ECC plugin"
  elif { "$CLAUDE_BIN" plugin marketplace list 2>/dev/null | grep -qw ecc ||
    "$CLAUDE_BIN" plugin marketplace add "$ECC_MARKETPLACE#$ECC_SHA" >/dev/null; } &&
    "$CLAUDE_BIN" plugin install ecc@ecc --scope user >/dev/null; then
    done_ "ECC plugin $ECC_VERSION"
  else
    missing "ECC plugin (install failed; in Claude Code run /plugin marketplace add $ECC_MARKETPLACE#$ECC_SHA, then /plugin install ecc@ecc)"
  fi

  local pack todo="" src
  for pack in $ECC_RULE_PACKS; do
    if [ ! -d "$CLAUDE_DIR/rules/ecc/$pack" ]; then todo="$todo $pack"; fi
  done
  if [ -z "$todo" ]; then
    ok "ECC rule packs ($ECC_RULE_PACKS)"
  elif [ "$CHECK" -eq 1 ]; then
    missing "ECC rule packs:$todo"
  else
    src="$(fetch_pinned "$ECC_REPO" "$ECC_SHA" rules)"
    mkdir -p "$CLAUDE_DIR/rules/ecc"
    for pack in $todo; do cp -R "$src/$pack" "$CLAUDE_DIR/rules/ecc/$pack"; done
    done_ "ECC rule packs:$todo"
  fi
}

install_graphify() {
  local want="${GRAPHIFY_SPEC##*==}" have
  if command -v graphify >/dev/null 2>&1; then
    have="$(graphify --version 2>/dev/null | head -n 1 | awk '{print $NF}')"
    if [ "$have" = "$want" ]; then
      ok "graphify CLI $have"
    elif replace_allowed && command -v uv >/dev/null 2>&1 && uv tool install -q --force "$GRAPHIFY_SPEC"; then
      done_ "graphify CLI $want (was ${have:-unknown})"
      # The skill belongs to the CLI version; refresh it so both match the pin.
      if [ -f "$CLAUDE_DIR/skills/graphify/SKILL.md" ] && graphify install --platform claude >/dev/null 2>&1; then
        done_ "skill graphify refreshed for $want"
      fi
    else
      differs "graphify CLI is ${have:-unknown}, pinned $want (--force installs the pin)"
    fi
  elif [ "$CHECK" -eq 1 ]; then
    missing "graphify CLI"
  elif command -v uv >/dev/null 2>&1 && uv tool install -q "$GRAPHIFY_SPEC"; then
    done_ "graphify CLI ($GRAPHIFY_SPEC; make sure uv's tool bin dir is on PATH)"
  else
    missing "graphify CLI (needs uv: https://docs.astral.sh/uv/)"
  fi
  if [ -f "$CLAUDE_DIR/skills/graphify/SKILL.md" ]; then
    ok "skill graphify"
  elif [ "$CHECK" -eq 0 ] && command -v graphify >/dev/null 2>&1 && graphify install --platform claude >/dev/null; then
    done_ "skill graphify"
  else
    missing "skill graphify (once the CLI is installed: graphify install --platform claude)"
  fi
}

install_design_md() {
  local dest="$CLAUDE_DIR/design-md" head
  if [ -e "$dest" ]; then
    head="$(git -C "$dest" rev-parse HEAD 2>/dev/null || echo unknown)"
    if [ "$head" = "$DESIGN_MD_SHA" ]; then
      ok "design library ($dest)"
      return
    fi
    if ! replace_allowed; then
      differs "design library at $dest is ${head:0:7}, pinned ${DESIGN_MD_SHA:0:7} (--force checks out the pin)"
      return
    fi
  elif [ "$CHECK" -eq 1 ]; then
    missing "design library ($dest)"
    return
  else
    git -c init.defaultBranch=main init -q "$dest"
  fi
  git -C "$dest" fetch -q --depth 1 "$DESIGN_MD_REPO" "$DESIGN_MD_SHA"
  git -C "$dest" checkout -q FETCH_HEAD
  done_ "design library @ ${DESIGN_MD_SHA:0:7}"
}

install_skill() { # <name> <repo-url> <sha> <subpath>
  local dest="$CLAUDE_DIR/skills/$1" marker="$CLAUDE_DIR/skills/$1/.claude-code-skills-sha" src
  if [ -f "$marker" ] && [ "$(cat "$marker")" = "$3" ]; then
    ok "skill $1 @ ${3:0:7}"
    return
  fi
  if [ -d "$dest" ] && ! replace_allowed; then
    differs "skill $1 (not the pinned ${3:0:7}; --force replaces it)"
    return
  fi
  if [ ! -d "$dest" ] && [ "$CHECK" -eq 1 ]; then
    missing "skill $1"
    return
  fi
  src="$(fetch_pinned "$2" "$3" "$4")"
  rm -rf "$dest"
  mkdir -p "$CLAUDE_DIR/skills"
  cp -R "$src" "$dest"
  printf '%s\n' "$3" >"$marker"
  done_ "skill $1 @ ${3:0:7}"
}

install_playwright() {
  local out
  if [ -z "$CLAUDE_BIN" ]; then
    missing "Playwright MCP (needs the claude CLI)"
  elif out="$("$CLAUDE_BIN" mcp get playwright 2>/dev/null)"; then
    case "$out" in
      *"$PLAYWRIGHT_MCP"*) ok "Playwright MCP ($PLAYWRIGHT_MCP)" ;;
      *) differs "Playwright MCP uses another version (pinned: $PLAYWRIGHT_MCP; claude mcp remove playwright, then re-run)" ;;
    esac
  elif [ "$CHECK" -eq 1 ]; then
    missing "Playwright MCP"
  elif "$CLAUDE_BIN" mcp add --scope user playwright -- npx -y "$PLAYWRIGHT_MCP" --isolated >/dev/null; then
    done_ "Playwright MCP ($PLAYWRIGHT_MCP, --isolated)"
  else
    missing "Playwright MCP (claude mcp add failed)"
  fi
}

CLAUDE_BIN="$(find_claude)"
if [ "$CHECK" -eq 1 ]; then echo "claude-code-skills: checking (no changes)"; else echo "claude-code-skills: installing what is missing"; fi
echo "Base tools"
check_tools
echo "Rules ($CLAUDE_DIR/rules)"
install_rules
echo "Playbook"
install_local_skill claude-code-skills
echo "ECC"
install_ecc
echo "Graphify"
install_graphify
echo "Design and browser QA"
install_design_md
install_skill impeccable "$IMPECCABLE_REPO" "$IMPECCABLE_SHA" plugin/skills/impeccable
install_skill design-taste-frontend "$TASTE_REPO" "$TASTE_SHA" skills/taste-skill
install_skill web-design-guidelines "$VERCEL_REPO" "$VERCEL_SHA" skills/web-design-guidelines
install_playwright

echo
if [ "$ISSUES" -eq 0 ]; then
  echo "All set. Restart Claude Code if anything was installed."
else
  echo "$ISSUES item(s) need attention (see above)."
  exit 1
fi
