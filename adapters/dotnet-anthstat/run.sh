#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
in="$(realpath "$1")"; out="$(realpath -m "$2")"
cd "$here"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
[ -f bin/Release/net10.0/adapter.dll ] || dotnet build -c Release -nologo -v q >/dev/null
dotnet bin/Release/net10.0/adapter.dll "$in" "$out"
