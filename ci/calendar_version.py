"""Allocate and validate Fair Freecam calendar releases using live fork refs."""
import argparse
from datetime import datetime, timezone
import re
import subprocess
import tomllib


def parse_version(value):
    """Legacy prereleases reserve their numeric slot; upstream 1.x tags do not."""
    match = re.fullmatch(r"v?([0-9]{2})\.([1-9]|1[0-2])\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?", value)
    return tuple(map(int, match.groups())) if match else None


def next_version(year, month, versions):
    prefix = (year, month)
    known = [v for value in versions if (v := parse_version(value)) is not None]
    if any(v[:2] > prefix for v in known):
        raise ValueError("A future calendar version is already reserved; check the clock/version.")
    patch = max((v[2] for v in known if v[:2] == prefix), default=-1) + 1
    return f"{year:02}.{month}.{patch}"


def validate_new(version, existing):
    candidate = parse_version(version)
    if candidate is None or version != f"{candidate[0]:02}.{candidate[1]}.{candidate[2]}":
        raise ValueError(f"Expected a stable calendar version, got {version}")
    latest = max((v for value in existing if (v := parse_version(value)) is not None), default=None)
    if latest is not None and candidate <= latest:
        raise ValueError(f"{version} is not newer than {latest[0]:02}.{latest[1]}.{latest[2]}")
    return candidate


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def metadata(ref=None):
    if ref is None:
        with open("metadata.toml", "rb") as f:
            return tomllib.load(f)["mod"]["version"]
    return tomllib.loads(git("show", f"{ref}:metadata.toml"))["mod"]["version"]


def tags():
    # Query origin, not cached local tags. Unpublished tags also reserve their slot.
    return [line.split("refs/tags/", 1)[1] for line in git("ls-remote", "--tags", "--refs", "origin").splitlines()]


def refresh_heads():
    git("fetch", "--no-tags", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*")


def reservations(exclude=""):
    refs = git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/release/", "refs/remotes/origin/upstream/").splitlines()
    return {
        branch: metadata(ref)
        for ref in refs
        if (branch := ref.removeprefix("refs/remotes/origin/")) != exclude
        and (branch.startswith("release/") or branch.startswith("upstream/release-"))
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["next", "validate-pr", "guard", "guard-existing"])
    parser.add_argument("--base", default="main")
    parser.add_argument("--head", default="")
    parser.add_argument("--version")
    args = parser.parse_args()
    try:
        existing = tags()
        if args.action == "next":
            refresh_heads()
            now = datetime.now(timezone.utc)
            print(next_version(now.year % 100, now.month,
                               [*existing, metadata(), metadata("origin/main"), *reservations().values()]))
        elif args.action == "validate-pr":
            refresh_heads()
            version = metadata()
            base = metadata(f"origin/{args.base}")
            automated = args.head.startswith(("release/", "upstream/release-"))
            if version != base or automated:
                candidate = validate_new(version, [*existing, base])
                for branch, reserved in reservations(args.head).items():
                    if parse_version(reserved) == candidate:
                        raise ValueError(f"{version} is already reserved by {branch}")
        elif args.action == "guard":
            validate_new(args.version or metadata(), existing)
        else:
            # Retrying the newest release is allowed; uploading an older one is not.
            version = args.version
            candidate = parse_version(version or "")
            if candidate is None:
                raise ValueError(f"Invalid calendar release: {version}")
            newer = [value for value in existing if (v := parse_version(value)) is not None and v > candidate]
            if newer:
                raise ValueError(f"Refusing outdated release {version}: newer tag(s) {', '.join(newer)}")
    except (ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Calendar version validation failed: {exc}\n")


if __name__ == "__main__":
    main()
