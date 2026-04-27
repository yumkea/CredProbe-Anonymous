#!/bin/bash
# Clean up leftover Ping_Key sandbox containers
# Use case: after a SIGKILL, containers may remain running; run this script to remove them

# Optionally pass the image name as the first argument; defaults to argus_runtime:0.2.0
IMAGE_NAME="${1:-argus_runtime:0.2.0}"

echo "Searching for containers using image: $IMAGE_NAME"

# Get the list of container IDs
CONTAINER_IDS=$(docker ps -a -q --filter "ancestor=$IMAGE_NAME")

if [ -z "$CONTAINER_IDS" ]; then
    echo "No containers found using image $IMAGE_NAME; skipping."
else
    echo "Found containers: $CONTAINER_IDS"
    echo "Removing..."
    docker rm -f $CONTAINER_IDS
    echo "Cleanup completed."
fi

# Show currently running containers (for confirmation)
echo ""
echo "Current running containers:"
docker ps --format "table {{.ID}}\t{{.Image}}\t{{.Status}}\t{{.Names}}"