"""Publish the contents of the static build without removing other remote files."""
import json
import os
from pathlib import Path, PurePosixPath

import paramiko


def setting(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Missing GitHub Actions setting: {name}")
    return value


def publish(sftp, destination):
    root = Path("dist")
    manifest = root / "scene/manifest.json"
    index = root / "index.html"
    assets = set(json.loads(manifest.read_text())["assets"].values())
    if not index.is_file() or not assets or not all((root / "scene" / f).is_file() for f in assets):
        raise SystemExit("Incomplete web build")

    # Work relative to the SFTP login directory unless given an absolute path.
    for part in destination.parts:
        try:
            sftp.chdir(part)
        except FileNotFoundError:
            sftp.mkdir(part)
            sftp.chdir(part)

    for folder in ("assets", "scene"):
        try:
            entries = sftp.listdir_attr(folder)
        except FileNotFoundError:
            sftp.mkdir(folder)
            entries = []
        sizes = {entry.filename: entry.st_size for entry in entries}
        for file in sorted((root / folder).iterdir()):
            if file == manifest:
                continue
            # Only reuse content-addressed scene files with a complete upload.
            if folder == "scene" and file.name in assets and sizes.get(file.name) == file.stat().st_size:
                continue
            sftp.put(str(file), f"{folder}/{file.name}")

    # Keep the old site usable while the large, hashed scene files transfer.
    for file in (manifest, index):
        sftp.put(str(file), file.relative_to(root).as_posix())
    print(f"Published Wiescheid with {len(assets)} scene assets.")


def main():
    host = setting("SFTP_HOST")
    destination = PurePosixPath(setting("SFTP_PATH"))
    if ".." in destination.parts:
        raise SystemExit("SFTP_PATH must not contain parent directory references")
    host_key = os.environ.get("SFTP_HOST_KEY")
    with paramiko.SSHClient() as client:
        if host_key:
            entry = paramiko.hostkeys.HostKeyEntry.from_line("server " + host_key.strip())
            if not entry or not entry.key:
                raise SystemExit("SFTP_HOST_KEY must contain a public host key in OpenSSH format")
            client.get_host_keys().add(host, entry.key.get_name(), entry.key)
        else:
            print("::warning::SFTP_HOST_KEY is unset. The SFTP server identity will not be verified.", flush=True)
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(host, username=setting("SFTP_USERNAME"), password=setting("SFTP_PASSWORD"),
                       allow_agent=False, look_for_keys=False, timeout=30, auth_timeout=30)
        with client.open_sftp() as sftp:
            sftp.get_channel().settimeout(90)
            publish(sftp, destination)


if __name__ == "__main__":
    main()
