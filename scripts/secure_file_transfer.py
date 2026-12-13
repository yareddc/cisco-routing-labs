"""Upload or download a file over SFTP and verify it with SHA-256.

Usage:
    python secure_file_transfer.py upload   HOST USER LOCAL_PATH REMOTE_PATH [--port 22]
    python secure_file_transfer.py download HOST USER LOCAL_PATH REMOTE_PATH [--port 22]

The password is prompted for (or read from the SFTP_PASSWORD environment
variable), so it never appears in the command line or in this file.
The host key must already be in ~/.ssh/known_hosts unless --accept-new-host-key is given.
"""

import argparse
import getpass
import hashlib
import os
import sys

import paramiko

CHUNK = 64 * 1024


def sha256_of(fileobj):
    """Return the SHA-256 hex digest of an open binary file object."""
    digest = hashlib.sha256()
    for chunk in iter(lambda: fileobj.read(CHUNK), b""):
        digest.update(chunk)
    return digest.hexdigest()


def local_hash(path):
    with open(path, "rb") as f:
        return sha256_of(f)


def remote_hash(sftp, path):
    # Hash the copy on the remote host by reading it back over SFTP.
    with sftp.open(path, "rb") as f:
        f.prefetch()
        return sha256_of(f)


def transfer(host, port, username, password, local_path, remote_path, direction,
             accept_new_host_key=False):
    """Copy the file in the given direction and verify both copies match."""
    if direction not in ("upload", "download"):
        raise ValueError("direction must be 'upload' or 'download'")

    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()
    ssh.set_missing_host_key_policy(
        paramiko.AutoAddPolicy() if accept_new_host_key else paramiko.RejectPolicy()
    )
    ssh.connect(host, port=port, username=username, password=password)
    try:
        sftp = ssh.open_sftp()
        try:
            if direction == "upload":
                sftp.put(local_path, remote_path)
            else:
                sftp.get(remote_path, local_path)

            src, dst = local_hash(local_path), remote_hash(sftp, remote_path)
            if src != dst:
                raise RuntimeError(f"integrity check failed: local {src} != remote {dst}")
            return src
        finally:
            sftp.close()
    finally:
        ssh.close()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("direction", choices=["upload", "download"])
    p.add_argument("host")
    p.add_argument("username")
    p.add_argument("local_path")
    p.add_argument("remote_path")
    p.add_argument("--port", type=int, default=22)
    p.add_argument("--accept-new-host-key", action="store_true",
                   help="trust a host key not yet in known_hosts (first connection only)")
    args = p.parse_args(argv)

    password = os.environ.get("SFTP_PASSWORD") or getpass.getpass(
        f"Password for {args.username}@{args.host}: ")
    try:
        digest = transfer(args.host, args.port, args.username, password,
                          args.local_path, args.remote_path, args.direction,
                          args.accept_new_host_key)
    except Exception as e:  # report any SSH/SFTP/IO failure cleanly
        print(f"Transfer failed: {e}", file=sys.stderr)
        return 1
    print(f"{args.direction.capitalize()} complete, SHA-256 verified: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
