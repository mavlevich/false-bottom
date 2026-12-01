#!/usr/bin/env bash
# Regression tests for tools/check-docs.sh and tools/check_links.py.
# Every case builds a throwaway git repository and checks the exit code and message.
# Usage: bash tools/tests/run.sh

here=$(cd "$(dirname "$0")" && pwd)
checker="$here/../check-docs.sh"

tmp_root=$(mktemp -d)
trap 'rm -rf "$tmp_root"' EXIT

# Isolate from the user's git config (LFS filters, hooks, identity).
export GIT_CONFIG_GLOBAL=/dev/null
export GIT_CONFIG_NOSYSTEM=1

passed=0
failed=0

new_repo() {
  local dir
  dir=$(mktemp -d "$tmp_root/repo.XXXXXX")
  cd "$dir" || exit 1
  git init -q -b main
  git config user.email test@example.com
  git config user.name test
  git config core.hooksPath /dev/null
  printf '%s\n' '*.png filter=lfs diff=lfs merge=lfs -text' > .gitattributes
  printf '# Title\n' > README.md
  mkdir -p docs
  printf '# Quality\n' > docs/quality.md
  printf '# My file\n' > "docs/my file.md"
  git add -A
  git commit -q -m "init"
}

# Put raw bytes into the index without any clean filter. Usage: add_blob PATH CONTENT
add_blob() {
  local sha
  sha=$(printf '%s' "$2" | git hash-object -w --no-filters --stdin)
  git update-index --add --cacheinfo "100644,$sha,$1"
}

# Usage: run_case NAME pass|fail TEXT COMMAND...  (TEXT must appear in the output of a failing case)
run_case() {
  local name=$1 expect=$2 text=$3 out rc
  shift 3
  out=$("$@" 2>&1)
  rc=$?
  if [ "$expect" = pass ] && [ "$rc" -eq 0 ]; then
    passed=$((passed + 1))
  elif [ "$expect" = fail ] && [ "$rc" -eq 1 ] && printf '%s' "$out" | grep -qF -- "$text"; then
    passed=$((passed + 1))
  else
    failed=$((failed + 1))
    echo "FAILED: $name (expected $expect, exit $rc)"
    printf '%s\n' "$out" | sed 's/^/    /'
  fi
}

valid_pointer() {
  printf 'version https://git-lfs.github.com/spec/v1\noid sha256:%s\nsize 12\n' "$(printf '%064d' 0)"
}

# Baseline
new_repo
run_case "clean repo passes" pass "" "$checker"

# Staged content versus working tree
new_repo
printf 'dash \xe2\x80\x94 here\n' > README.md
git add README.md
printf 'clean\n' > README.md
run_case "staged dash is caught after the worktree was fixed" fail "long dashes" "$checker" --staged
run_case "worktree check alone sees the fixed file" pass "" "$checker" --worktree
run_case "default mode catches the staged dash" fail "long dashes" "$checker"

new_repo
printf 'dash \xe2\x80\x94 here\n' > untracked.md
run_case "untracked file is checked in worktree mode" fail "long dashes" "$checker" --worktree
run_case "untracked file is not part of the staged check" pass "" "$checker" --staged

# Text hygiene
new_repo
printf 'trailing   \n' > README.md
run_case "trailing spaces" fail "trailing whitespace" "$checker" --worktree
printf 'trailing\t\n' > README.md
run_case "trailing tab" fail "trailing whitespace" "$checker" --worktree
printf '\xd0\xbf\xd1\x80\xd0\xb8\xd0\xb2\xd0\xb5\xd1\x82\n' > README.md
run_case "cyrillic" fail "Cyrillic" "$checker" --worktree
printf 'no final newline' > README.md
run_case "missing final newline" fail "final newline" "$checker" --worktree

# Large files and LFS pointers (index entries are written directly, so no filter interferes)
new_repo
head -c 11000000 /dev/zero | tr '\0' 'a' > big.dat
run_case "big file outside LFS" fail "over 10 MB" "$checker" --worktree

new_repo
add_blob fake.png $'fakepng\n'
run_case "binary without a pointer" fail "not a valid LFS pointer" "$checker" --staged

new_repo
add_blob fake.png $'version https://git-lfs.github.com/spec/v1\n'
run_case "pointer with only a version line" fail "not a valid LFS pointer" "$checker" --staged

new_repo
add_blob fake.png "$(valid_pointer)"$'\ngarbage\n'
run_case "pointer with an extra garbage line" fail "not a valid LFS pointer" "$checker" --staged

new_repo
add_blob fake.png "$(valid_pointer)"$'\nsize 13\n'
run_case "pointer with a duplicated size field" fail "not a valid LFS pointer" "$checker" --staged

new_repo
add_blob ok.png "$(valid_pointer)"$'\n'
run_case "valid pointer" pass "" "$checker" --staged

new_repo
add_blob empty.png ""
run_case "empty file under an LFS rule" pass "" "$checker" --staged

# Staged mode reads attribute rules from the index, not from the working tree
new_repo
# Emptied, not deleted: when the file is missing from the working tree git falls back to the index.
: > .gitattributes
add_blob fake.png $'fakepng\n'
run_case "staged mode keeps an LFS rule that was deleted only in the worktree" fail "not a valid LFS pointer" "$checker" --staged

new_repo
git rm -q --cached .gitattributes
add_blob fake.png $'fakepng\n'
run_case "staged mode ignores an LFS rule that exists only in the worktree" pass "" "$checker" --staged

# Markdown links
new_repo
printf '[Quality](docs/quality.md "Quality guide")\n' > README.md
run_case "link with a title" pass "" "$checker" --worktree

new_repo
printf '[a](<docs/my file.md>) and [b](docs/my%%20file.md) and [c](https://example.com) and [d](#anchor)\n' > README.md
run_case "angle brackets, percent encoding, external and anchor links" pass "" "$checker" --worktree

new_repo
# The backticks below are literal Markdown, not command substitution.
# shellcheck disable=SC2016
printf 'Example:\n\n```\n[x](nope.md)\n```\n\nand inline `[y](nope2.md)` code.\n' > README.md
run_case "links inside code are ignored" pass "" "$checker" --worktree

new_repo
printf '[Missing][target]\n\n[target]: absent.md\n' > README.md
run_case "broken reference link definition" fail "absent.md" "$checker" --worktree

new_repo
printf '[Missing][nolabel]\n' > README.md
run_case "undefined link reference" fail "undefined link reference" "$checker" --worktree

new_repo
printf '[Quality][q] and [collapsed][]\n\n[q]: docs/quality.md "Title"\n[collapsed]: docs/quality.md\n' > README.md
run_case "valid reference links" pass "" "$checker" --worktree

new_repo
printf '[x](docs/missing.md)\n' > README.md
run_case "broken inline link" fail "docs/missing.md" "$checker" --worktree

# The link checker itself failing must fail the whole run
tools_copy=$(mktemp -d "$tmp_root/tools.XXXXXX")
cp "$here/../check-docs.sh" "$here/../check_links.py" "$tools_copy/"

new_repo
printf 'def (:\n' > "$tools_copy/check_links.py"
run_case "syntax error in the link checker" fail "could not run" "$tools_copy/check-docs.sh" --worktree

new_repo
rm "$tools_copy/check_links.py"
run_case "missing link checker" fail "could not run" "$tools_copy/check-docs.sh" --worktree

# AI attribution in commit messages
new_repo
git update-ref refs/remotes/origin/main HEAD
printf 'a\n' > a.md
git add a.md
git commit -q -m "Add a" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
run_case "AI co-author trailer" fail "AI attribution" env BASE_REF=main "$checker" --worktree

new_repo
git update-ref refs/remotes/origin/main HEAD
printf 'a\n' > a.md
git add a.md
git commit -q -m "Add a" -m "Co-Authored-By: Jane Doe <jane@example.com>"
run_case "human co-author trailer is allowed" pass "" env BASE_REF=main "$checker" --worktree

echo "Passed: $passed, failed: $failed"
[ "$failed" -eq 0 ]
