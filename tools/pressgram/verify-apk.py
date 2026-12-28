#!/usr/bin/env python3
"""Check the installed package identity, build variant, native libraries and SDK markers."""
import hashlib
import os
import subprocess
import sys
import zipfile
from pathlib import Path


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def verify(apk, tools):
    badging = subprocess.check_output([tools / "aapt2", "dump", "badging", apk], text=True)
    require("package: name='im.pgram.android.debug'" in badging, "Invalid package")
    require("application-label:'Pressgram Dev'" in badging, "Invalid display name")
    require("application-debuggable" in badging, "Not a debug build")
    require("targetSdkVersion:'36'" in badging, "Unexpected target SDK")
    subprocess.run([tools / "apksigner", "verify", apk], check=True)
    resources = subprocess.check_output([tools / "aapt2", "dump", "resources", apk], text=True)
    for key in ("google_app_id", "google_api_key", "gcm_defaultSenderId", "io.element.android.debug"):
        require(key not in resources, f"Unexpected resource: {key}")
    expected = {b"im.pgram.android.debug", b"x.pgram.im", b"LocalCommunityRegistryService"}
    forbidden = (
        b"MockCommunityRegistryService", b"LoggingCommunityRegistryService",
        b"https://matrix.org/_matrix/push/v1/notify", b"im.vector.app.android",
        b"https://rageshakes.element.io/api/submit", b"Lcom/posthog/android/PostHogAndroid;",
        b"Lio/sentry/android/core/SentryAndroid;", b"Lcom/google/firebase/messaging/FirebaseMessaging;",
    )
    with zipfile.ZipFile(apk) as archive:
        names = archive.namelist()
        require(any(s.startswith("lib/") and s.endswith(".so") for s in names), "Missing native code")
        for path in names:
            if path.endswith(".dex"):
                dex = archive.read(path)
                expected = {key for key in expected if key not in dex}
                for key in forbidden:
                    require(key not in dex, f"Unexpected DEX marker: {key.decode()}")
    require(not expected, f"Missing DEX markers: {expected}")
    with apk.open("rb") as stream:
        print(hashlib.file_digest(stream, "sha256").hexdigest(), " " + apk.name)


if __name__ == "__main__":
    require(len(sys.argv) > 1, "Pass at least one F-Droid debug APK")
    tools = Path(os.environ["ANDROID_HOME"]) / "build-tools/36.0.0"
    for file in sys.argv[1:]:
        verify(Path(file), tools)
