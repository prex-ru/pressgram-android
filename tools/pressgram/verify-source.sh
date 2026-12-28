#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
base=ad56b01e4a2e5a8c3cfe1aa97c5aa0864c395338
tree=cb6515c5b6dce93bc2326369ceb65ddd42bbe583
if ! git cat-file -e "$base^{commit}" 2>/dev/null; then
    git fetch --no-tags --depth=1 https://github.com/element-hq/element-x-android.git "$base"
fi
[[ $(git rev-parse "$base^{tree}") == "$tree" ]] || exit 1
echo "Element X Android: $base"
echo "Pressgram: $(git rev-parse HEAD)"
git diff --no-ext-diff --no-textconv --name-status "$base" --

# Configuration and onboarding differ; the Matrix, messaging and crypto paths must not.
paths=(
    libraries/matrix libraries/cryptography libraries/encrypted-db libraries/session-storage
    libraries/network libraries/oidc libraries/textcomposer libraries/push/impl
    features/messages features/call features/roomdetails features/securebackup features/verifysession
    services/analytics services/analyticsproviders gradle/libs.versions.toml gradle/wrapper
    app/src/main/AndroidManifest.xml
    libraries/designsystem/src/main/kotlin/io/element/android/libraries/designsystem/theme/components/TextField.kt
)
git diff --no-ext-diff --no-textconv --exit-code --stat "$base" -- "${paths[@]}"
if [[ -n $(git ls-files --others --exclude-standard -- "${paths[@]}") ]]; then
    echo "Untracked files in protected source directories." >&2
    exit 1
fi
echo "Protected paths match the upstream tree."
