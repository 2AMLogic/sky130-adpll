#!/usr/bin/env python3
"""Hash the PDK files the sim/dco screen reads, on the host that runs this.

`klt sim` leaves a `$PDK_ROOT/...` include to the executing host and records
no hash for it (`unhashed_reason: env_var`), so the archived screen reports
name the cell deck the workers read but not its bytes. This script is run ON
a worker of the same image (a `repo-script` batch job, see
`sim/dco/README.md`) and writes what that host has at the same path:

  * the cell deck the bench includes, by the include's own target string;
  * the three identities every archived job did report -- the model library,
    the `SOURCES` stamp and the ngspice binary -- so the record can be tied
    to those jobs by content and not only by image name;
  * the image's own manifest and, from instance metadata, its AMI;
  * when each file's inode last changed and when the host booted: a file
    older than the boot came with the image, it was not fetched by the job;
  * this script's own SHA-256, so a record names the code that wrote it.

Stdlib only. Run from the repo root with `PDK_ROOT` set:

    PDK_ROOT=$HOME/.ciel python3 sim/dco/worker_deck_digest.py [OUT.json]

A missing `PDK_ROOT`, PDK file or ngspice is an error (exit 1), never a
skipped field: a record without the deck digest is not evidence. The image
manifest and the instance metadata are absent off the fleet and recorded as
null there (`AWS_EC2_METADATA_DISABLED=true` skips the metadata lookup).
"""

import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

SCHEMA = "sky130-adpll/worker-deck-digest/1"
REPO = Path(__file__).resolve().parents[2]
VARIANT = "sky130A"
DEFAULT_OUT = "sim/dco/worker-digest/digest.json"
# Role -> path under $PDK_ROOT/sky130A. `cell_deck` is the `.include` target
# of sim/dco/dco_tb.spice; `models_lib` is request.json's `models.lib`.
PDK_FILES = {
    "cell_deck": "libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice",
    "models_lib": "libs.tech/combined/sky130.lib.spice",
    "sources": "SOURCES",
}
IMAGE_MANIFEST = "/etc/eda-batch-image.json"
# The manifest's identity fields only; the rest (certificate bundles, storage
# locations) describes the fleet, not the PDK or the tools that ran.
MANIFEST_FIELDS = ("schema", "built_at", "pin_digest", "base_ami", "source_commit", "tools", "pdk")
IMDS = "http://169.254.169.254/latest"


def utc(seconds):
    stamp = datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc)
    return stamp.strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def pdk_entry(root, relative):
    path = Path(root) / VARIANT / relative
    if not path.is_file():
        raise SystemExit(f"FATAL: {path} is not a file (PDK_ROOT={root})")
    stat = path.stat()
    return {
        "target": f"$PDK_ROOT/{VARIANT}/{relative}",
        "path": str(path),
        "realpath": os.path.realpath(path),
        "bytes": stat.st_size,
        "sha256": sha256_file(path),
        "mtime": utc(stat.st_mtime),
        # The inode change time cannot be set from user space, so it bounds
        # when these bytes last changed on this volume.
        "ctime": utc(stat.st_ctime),
        "on_root_filesystem": stat.st_dev == os.stat("/").st_dev,
    }


def simulator():
    binary = shutil.which("ngspice")
    if binary is None:
        raise SystemExit("FATAL: ngspice is not on PATH")
    banner = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=60)
    return {
        "selected_path": binary,
        "realpath": os.path.realpath(binary),
        "binary_sha256": sha256_file(binary),
        "version_banner": banner.stdout,
    }


def image_manifest():
    """The image's own manifest, or None off the fleet (no such file)."""
    path = Path(IMAGE_MANIFEST)
    if not path.is_file():
        return None
    entry = {"path": IMAGE_MANIFEST, "sha256": sha256_file(path)}
    try:
        manifest = json.loads(path.read_text())
    except ValueError as error:
        entry["unparsed_reason"] = str(error)
        return entry
    entry["fields"] = {key: manifest[key] for key in MANIFEST_FIELDS if key in manifest}
    return entry


def boot_time():
    """When this host booted (Linux `/proc/stat` btime), or None elsewhere."""
    try:
        for line in Path("/proc/stat").read_text().splitlines():
            if line.startswith("btime "):
                return utc(int(line.split()[1]))
    except (OSError, ValueError):
        pass
    return None


def instance_identity():
    """AMI and instance type from EC2 instance metadata, or None off EC2."""
    if os.environ.get("AWS_EC2_METADATA_DISABLED", "").lower() == "true":
        return None
    try:
        request = urllib.request.Request(
            f"{IMDS}/api/token", method="PUT",
            headers={"X-aws-ec2-metadata-token-ttl-seconds": "60"})
        token = urllib.request.urlopen(request, timeout=3).read().decode()

        def read(key):
            item = urllib.request.Request(f"{IMDS}/meta-data/{key}",
                                          headers={"X-aws-ec2-metadata-token": token})
            return urllib.request.urlopen(item, timeout=3).read().decode()

        return {"source": "imds", "ami_id": read("ami-id"), "instance_id": read("instance-id"),
                "instance_type": read("instance-type"),
                "availability_zone": read("placement/availability-zone")}
    except OSError:
        return None


def klt_version():
    binary = shutil.which("klt")
    if binary is None:
        return None
    result = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=60)
    return result.stdout.strip() or None


def main(argv):
    out = Path(argv[1] if len(argv) > 1 else DEFAULT_OUT)
    root = os.environ.get("PDK_ROOT")
    if not root:
        raise SystemExit("FATAL: PDK_ROOT is not set")
    files = {role: pdk_entry(root, relative) for role, relative in PDK_FILES.items()}
    # klt's `sources-sha256` stamp hashes the trimmed SOURCES text, not the
    # file bytes; record both so the stamp in a `klt sim` report is comparable.
    stamp_text = Path(files["sources"]["path"]).read_text().strip()
    files["sources"]["stamp_text"] = stamp_text
    files["sources"]["stamp_sha256"] = hashlib.sha256(stamp_text.encode()).hexdigest()
    script = Path(__file__).resolve()
    record = {
        "schema": SCHEMA,
        "observed_at": utc(time.time()),
        "script": {"path": script.relative_to(REPO).as_posix(), "sha256": sha256_file(script)},
        "host": {"boot_time": boot_time()},
        "pdk": {"variant": VARIANT, "root": root, "files": files},
        "simulator": simulator(),
        "klt_version": klt_version(),
        "instance": instance_identity(),
        "image_manifest": image_manifest(),
        # Set by the repo-script runner; None on a local run.
        "source_commit": os.environ.get("RS_SOURCE_COMMIT") or None,
        "source_tarball_sha256": os.environ.get("RS_SRC_SHA256") or None,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(f"{files['cell_deck']['sha256']}  {files['cell_deck']['path']}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
