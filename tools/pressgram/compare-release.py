#!/usr/bin/env python3
"""Compare pre-R8 class files with Element X and verify the native SDK in APKs or bundles."""
import argparse
import hashlib
import os
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = "ad56b01e4a2e5a8c3cfe1aa97c5aa0864c395338"
VERSION = "26.03.24"
SDK_SHA256 = "bff136ea9e4b0f805f086b66ca12c1b45bd288116a9a2aa52415050a4aa6d405"
MODULES = (
    "libraries/cryptography/impl", "libraries/encrypted-db", "libraries/network", "libraries/oidc/impl",
    "libraries/session-storage/impl", "libraries/matrix/api", "libraries/matrix/impl", "libraries/push/impl",
    "libraries/textcomposer/impl", "features/messages/impl", "features/roomdetails/impl", "features/call/impl",
    "features/securebackup/impl", "features/verifysession/impl",
)
JAR = "build/intermediates/runtime_library_classes_jar/release/bundleLibRuntimeToJarRelease/classes.jar"
OIDC = {
    "https://element.io": "https://pgram.im/apps/android",
    "https://element.io/mobile-icon.png": "https://pgram.im/pressgram-logo-blue.png",
    "https://element.io/acceptable-use-policy-terms": "https://pgram.im/terms",
    "https://element.io/privacy": "https://pgram.im/privacy",
}
PUSH = {"im.vector.app.android": "im.pgram.android"}
CONSTANTS = {
    "io/element/android/libraries/matrix/api/BuildConfig.class": OIDC,
    "io/element/android/libraries/matrix/api/auth/OidcConfig.class": OIDC,
    "io/element/android/libraries/matrix/impl/auth/OidcConfigurationProvider.class": OIDC,
    "io/element/android/libraries/push/impl/DefaultPusherSubscriber.class": PUSH,
    "io/element/android/libraries/push/impl/test/DefaultTestPush.class": PUSH,
}


def require(value, message):
    if not value:
        raise SystemExit(message)


def revision(root):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()
    require(not git("status", "--porcelain"), f"Uncommitted changes in {root.name}")
    return git("rev-parse", "HEAD")


def constant(value):
    # All explicitly permitted strings here are ASCII CONSTANT_Utf8 entries.
    raw = value.encode("ascii")
    return b"\x01" + len(raw).to_bytes(2, "big") + raw


def compare_class(name, before, after):
    if before == after:
        return False
    require(name in CONSTANTS, f"Unexpected change: {name}")
    for old, new in CONSTANTS[name].items():
        require(before.count(constant(old)) == 1, f"Unrecognized constant pool: {name}")
        before = before.replace(constant(old), constant(new))
    require(before == after, f"Changes beyond approved string constants: {name}")
    return True


def compare(upstream, build):
    require(revision(upstream) == UPSTREAM, "Incorrect upstream revision")
    head = revision(ROOT)
    print(f"Pressgram {head} / Element X {UPSTREAM}", flush=True)
    if build:
        tasks = [":" + module.replace("/", ":") + ":bundleLibRuntimeToJarRelease" for module in MODULES]
        for checkout in (upstream, ROOT):
            subprocess.run(["./gradlew", "--no-configuration-cache", "--no-build-cache", "--max-workers=3",
                            "--rerun-tasks", *tasks], cwd=checkout, check=True)
    changed = set()
    total = 0
    for module in MODULES:
        with zipfile.ZipFile(upstream / module / JAR) as original, zipfile.ZipFile(ROOT / module / JAR) as fork:
            before = sorted(s for s in original.namelist() if s.endswith(".class"))
            after = sorted(s for s in fork.namelist() if s.endswith(".class"))
            require(before and before == after and len(set(before)) == len(before), f"Class list mismatch: {module}")
            for name in before:
                if compare_class(name, original.read(name), fork.read(name)):
                    changed.add(name)
            print(f"{module}: {len(before)}")
            total += len(before)
    require(changed == set(CONSTANTS), "Incomplete or stale build: configuration changes missing")
    require(revision(ROOT) == head and revision(upstream) == UPSTREAM, "Sources changed during comparison")
    print(f"Identical: {total - len(changed)} / {total}. Only approved string constants differ in:")
    for name in sorted(changed):
        print(name)


def verify_native(package):
    home = Path(os.environ.get("GRADLE_USER_HOME", Path.home() / ".gradle"))
    folder = home / "caches/modules-2/files-2.1/org.matrix.rustcomponents/sdk-android" / VERSION
    jars = list(folder.glob(f"*/sdk-android-{VERSION}.aar"))
    require(len(jars) == 1, "Expected one sdk-android AAR in the Gradle dependency cache")
    with jars[0].open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == SDK_SHA256, "Unexpected Maven component")
    with zipfile.ZipFile(jars[0]) as aar, zipfile.ZipFile(package) as app:
        paths = [s for s in app.namelist() if s.endswith("/libmatrix_sdk_ffi.so")]
        require(paths and len(set(paths)) == len(paths), "Missing or duplicate native SDK")
        for path in paths:
            abi = path.split("/")[-2]
            expected = aar.read("jni/" + abi + "/libmatrix_sdk_ffi.so")
            require(app.read(path) == expected, f"Modified native SDK: {path}")
            print(package.name, abi, hashlib.sha256(expected).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, help="Clean checkout of the exact Element X revision")
    parser.add_argument("--build", action="store_true", help="Recompile the specified modules in both checkouts")
    parser.add_argument("packages", nargs="*", type=Path, help="Compare libmatrix_sdk_ffi.so in these APKs/AABs")
    options = parser.parse_args()
    if not options.upstream and (options.build or not options.packages):
        parser.error("Provide --upstream to compare classes or a package path to inspect native libraries")
    if options.upstream:
        compare(options.upstream.resolve(), options.build)
    for bundle in options.packages:
        verify_native(bundle)
