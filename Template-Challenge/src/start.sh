#!/bin/bash
# Only for hosted challenges (web or nc): starts the challenge on the challenge server.
# Run from this src/ folder. Delete this file if the challenge has no server.
cd "$(dirname "$0")"
docker compose up -d --build
