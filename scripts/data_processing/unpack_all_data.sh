#!/usr/bin/env bash
set -euo pipefail

archive=""
expected_sha=""
dest_dir="."

usage() {
  echo "Usage: $0 --archive <path> --sha256 <hex> [--dest <dir>]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --archive)
      archive="$2"; shift 2;;
    --sha256)
      expected_sha="$2"; shift 2;;
    --dest)
      dest_dir="$2"; shift 2;;
    -h|--help)
      usage; exit 0;;
    *)
      echo "Unknown arg: $1" >&2; usage; exit 1;;
  esac
done

if [[ -z "$archive" || -z "$expected_sha" ]]; then
  usage; exit 1
fi

if [[ ! -f "$archive" ]]; then
  echo "Archive not found: $archive" >&2; exit 1
fi

echo "Verifying SHA-256 for $archive ..."
actual_sha=$(shasum -a 256 "$archive" | awk '{print $1}')
if [[ "$actual_sha" != "$expected_sha" ]]; then
  echo "Checksum mismatch!" >&2
  echo " expected: $expected_sha" >&2
  echo "   actual: $actual_sha" >&2
  exit 1
fi
echo "Checksum OK. Extracting to $dest_dir ..."

mkdir -p "$dest_dir"
tar -xzf "$archive" -C "$dest_dir"
echo "Done."


