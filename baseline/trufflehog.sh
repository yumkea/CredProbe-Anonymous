#!/bin/bash

# --- Configuration ---
# Recommendation: use an absolute path or ensure the working directory is correct
DEFAULT_DIR="_dataset/commonleak"
TARGET_PATH=${1:-$DEFAULT_DIR}

OUTPUT_RAW="./trufflehog/trufflehog_raw.jsonl"
OUTPUT_LIVE="./trufflehog/verified_keys.jsonl"

# Auto-create output directory to avoid "No such file or directory" on redirect
mkdir -p "$(dirname "$OUTPUT_RAW")" "$(dirname "$OUTPUT_LIVE")"

# --- 1. Check path ---
if [ ! -d "$TARGET_PATH" ]; then
    echo "Error: path '$TARGET_PATH' does not exist"
    exit 1
fi

# --- 2. Check dependencies ---
for cmd in trufflehog jq; do
    if ! command -v $cmd &> /dev/null; then
        echo "Error: missing tool '$cmd' — please install it first (sudo apt install $cmd)"
        exit 1
    fi
done

echo "Scan started: $TARGET_PATH"
echo "Verification mode: enabled"
echo "--------------------------------------------------"

# --- 3. Run scan ---
# trufflehog v3 enables verification by default; info logs go to stderr
trufflehog filesystem "$TARGET_PATH" \
    --json \
    --no-update \
    --concurrency=16 > "$OUTPUT_RAW" 2>/dev/null

# --- 4. Statistics and filtering ---
if [ ! -s "$OUTPUT_RAW" ]; then
    echo "Scan complete: no suspected leaks found."
    rm -f "$OUTPUT_RAW"
else
    # Extract verified keys (note: trufflehog v3 uses title-case field .Verified)
    jq -c 'select(.Verified == true)' "$OUTPUT_RAW" > "$OUTPUT_LIVE"
    
    # Count total suspected and verified-live keys
    TOTAL_FOUND=$(wc -l < "$OUTPUT_RAW")
    LIVE_COUNT=$(wc -l < "$OUTPUT_LIVE")

    echo "Scan statistics:"
    echo "   - Total suspected keys: $TOTAL_FOUND"
    echo "   - Verified live:        $LIVE_COUNT"

    if [ "$LIVE_COUNT" -gt 0 ]; then
        echo "CRITICAL ALERT: live keys detected!"
        echo "----------------Preview----------------"
        # Compatible display for different metadata structures
        jq -r '"Type: \(.DetectorName) | File: \(.SourceMetadata.Data.Filesystem.file // "unknown")"' "$OUTPUT_LIVE"
    else
        echo "Info: $TOTAL_FOUND suspected keys found, but all failed live verification."
    fi
fi

echo "--------------------------------------------------"
echo "Completed at: $(date "+%Y-%m-%d %H:%M:%S")"
