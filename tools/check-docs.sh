#!/usr/bin/env bash
# Repository checks. The same script runs locally and in CI (.github/workflows/docs-check.yml).
#
# Usage: tools/check-docs.sh [--worktree | --staged]
#   --worktree  files in the working tree: tracked plus untracked (not ignored)
#   --staged    exact content of the git index, which is what the next commit contains
#   no flag     both
# Optional: BASE_REF=main also checks commit messages in origin/$BASE_REF..HEAD for AI attribution.
#
# Written for bash 3.2 (macOS default): no mapfile, no empty-array expansion without a guard.
# Markdown link checking needs python3 (tools/check_links.py).
# LFS pointer validation needs git-lfs, but only when LFS-managed files exist.

script_dir=$(cd "$(dirname "$0")" && pwd)
cd "$(git rev-parse --show-toplevel)" || exit 1
root=$(pwd)

# Byte-wise matching keeps these checks portable between macOS and Linux grep.
export LC_ALL=C

case "${1:-}" in
  "") modes="worktree staged" ;;
  --worktree) modes="worktree" ;;
  --staged) modes="staged" ;;
  *) echo "Usage: tools/check-docs.sh [--worktree | --staged]" >&2; exit 2 ;;
esac

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

failures=0
current_mode=""

fail() {
  echo "FAIL [$current_mode]: $1"
  shift
  for line in "$@"; do
    printf '  %s\n' "${line//$'\n'/$'\n  '}"
  done
  failures=$((failures + 1))
}

# Whether path $1 is managed by Git LFS. Staged mode reads .gitattributes from the index only,
# worktree mode reads the working tree, so each mode sees the rules it is checking.
is_lfs() {
  if [ "$current_mode" = staged ]; then
    git -C "$root" check-attr --cached filter -- "$1" | grep -q 'filter: lfs'
  else
    git -C "$root" check-attr filter -- "$1" | grep -q 'filter: lfs'
  fi
}

# Pointer validation is done by git-lfs itself (an empty file is valid).
lfs_pointer_ok() {
  git lfs pointer --check --file="$1" >/dev/null 2>&1
}

check_tree() {
  current_mode=$1
  local base f
  local files=() text_files=() md_files=()

  if [ "$current_mode" = staged ]; then
    base="$work/staged"
    rm -rf "$base"
    mkdir -p "$base"
    while IFS= read -r -d '' f; do
      mkdir -p "$base/$(dirname "$f")"
      git show ":$f" > "$base/$f"
      files+=("$f")
    done < <(git ls-files -z)
  else
    base="$root"
    while IFS= read -r -d '' f; do
      [ -f "$f" ] && files+=("$f")
    done < <(git ls-files -z --cached --others --exclude-standard)
  fi

  in_base() { (cd "$base" && "$@"); }

  # Text files only: skip LFS-managed files and binaries.
  for f in "${files[@]}"; do
    if is_lfs "$f"; then continue; fi
    if [ ! -s "$base/$f" ] || grep -Iq . "$base/$f" 2>/dev/null; then
      text_files+=("$f")
      case "$f" in *.md) md_files+=("$f") ;; esac
    fi
  done

  local hits tab
  tab=$(printf '\t')
  if [ ${#text_files[@]} -gt 0 ]; then
    # 1. Long dashes (em dash U+2014, en dash U+2013 as UTF-8 bytes).
    hits=$(in_base grep -nE $'\xe2\x80[\x93\x94]' "${text_files[@]}" 2>/dev/null)
    [ -z "$hits" ] || fail "long dashes found, use commas, colons or periods" "$hits"

    # 2. Cyrillic (repository text is English). Cyrillic UTF-8 starts with bytes D0 or D1.
    hits=$(in_base grep -n $'[\xd0\xd1]' "${text_files[@]}" 2>/dev/null)
    [ -z "$hits" ] || fail "Cyrillic text found, repository text is English" "$hits"

    # 3. Trailing whitespace (spaces and tabs).
    hits=$(in_base grep -nE "[ ${tab}]+\$" "${text_files[@]}" 2>/dev/null)
    [ -z "$hits" ] || fail "trailing whitespace" "$hits"

    # 4. Final newline.
    local missing=()
    for f in "${text_files[@]}"; do
      [ -s "$base/$f" ] || continue
      [ "$(tail -c 1 "$base/$f" | wc -l)" -eq 1 ] || missing+=("$f")
    done
    [ ${#missing[@]} -eq 0 ] || fail "missing final newline" "${missing[@]}"
  fi

  # 5. Local Markdown links and link references point to existing files.
  if [ ${#md_files[@]} -gt 0 ]; then
    if command -v python3 >/dev/null 2>&1; then
      # check_links.py exits 3 for broken links. Any other non-zero code (an unhandled exception
      # exits 1, a missing script exits 2) means the checker itself failed and must never look
      # like a pass. stderr is captured too.
      local link_rc
      hits=$(printf '%s\0' "${md_files[@]}" | python3 -I "$script_dir/check_links.py" "$base" 2>&1)
      link_rc=$?
      if [ "$link_rc" -eq 3 ]; then
        fail "broken Markdown links" "$hits"
      elif [ "$link_rc" -ne 0 ]; then
        fail "Markdown link check could not run (exit code $link_rc)" "$hits"
      fi
    else
      fail "python3 not found, it is needed for the Markdown link check"
    fi
  fi

  # 6. LFS-managed files are valid LFS pointers in the index; other files stay under 10 MB.
  local bad=() size lfs_missing=0
  for f in "${files[@]}"; do
    if is_lfs "$f"; then
      # Only indexed files can be verified. An untracked file will be converted by LFS on git add.
      git -C "$root" ls-files --error-unmatch -- "$f" >/dev/null 2>&1 || continue
      if ! command -v git-lfs >/dev/null 2>&1; then
        lfs_missing=1
        continue
      fi
      git -C "$root" show ":$f" > "$work/blob"
      lfs_pointer_ok "$work/blob" || bad+=("$f is matched by an LFS rule but is not a valid LFS pointer in the index")
    else
      size=$(wc -c < "$base/$f")
      [ "$size" -le 10485760 ] || bad+=("$f is over 10 MB and not managed by LFS")
    fi
  done
  [ "$lfs_missing" -eq 0 ] || bad+=("git-lfs is not installed but LFS-managed files exist: install it (brew install git-lfs)")
  [ ${#bad[@]} -eq 0 ] || fail "large file or LFS problems" "${bad[@]}"
}

for mode in $modes; do
  check_tree "$mode"
done

# 7. AI attribution in commit messages (the commit-msg hook is local, this catches the rest).
current_mode="commits"
if [ -n "${BASE_REF:-}" ] && git rev-parse --verify -q "origin/$BASE_REF" >/dev/null; then
  hits=$(git log --no-merges --format='%h %B' "origin/$BASE_REF..HEAD" \
    | grep -iE '(co-authored-by:|generated (with|by) ).*(claude|anthropic|openai|chatgpt|codex|copilot|gemini|cursor|aider)')
  [ -z "$hits" ] || fail "AI attribution in commit messages" "$hits"
fi

if [ "$failures" -eq 0 ]; then
  echo "All checks passed."
  exit 0
fi
echo "$failures check(s) failed."
exit 1
