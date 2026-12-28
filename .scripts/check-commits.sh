#!/usr/bin/env bash

# Check the messages of the commits after <base>, up to <head>.
# Usage: check-commits.sh <base> <head>
#
# The first push of a repository has no base: GitHub gives only zeros. After a
# forced push the base can be gone. Then all commits are checked, apart from
# the first one of the repository, which need not have a type.
# `cog check` can't do this: it needs a release tag, or includes that first commit.

if (($# != 2)); then
    printf 'usage: %s <base> <head>\n' "$0" >&2
    exit 2
fi
base=$1
head=$2
if [[ -n $base ]] && git cat-file -e "$base^{commit}" 2>/dev/null; then
    commits=$(git rev-list --no-merges "$base..$head")
    rc=$?
else
    printf 'there is no commit "%s": checking all commits after the first one\n' "$base"
    commits=$(git rev-list --no-merges --min-parents=1 "$head")
    rc=$?
fi
if ((rc != 0)); then
    printf 'cannot list the commits up to %s\n' "$head" >&2
    exit 2
fi
failed=0
for commit in $commits; do
    message=$(git log -1 --format=%B "$commit") || exit $?
    if ! cog verify "$message"; then
        printf '%s has no conventional commit message\n' "$commit" >&2
        failed=1
    fi
done
exit "$failed"
