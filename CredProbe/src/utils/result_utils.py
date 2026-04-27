"""
Result formatting utilities.
Used to format structured output into human-readable strings.
"""


def format_results(output: dict) -> str:
    """
    Format structured output into a human-readable string.

    Args:
        output: Structured output dictionary returned by engine.run()

    Returns:
        Formatted result string
    """
    lines = []

    summary = output.get("summary", {})
    config = output.get("config", {})
    credentials = output.get("credentials", [])
    extracted = output.get("extracted_credentials", [])
    extraction = output.get("extraction", {})
    details = output.get("details", {})

    # Summary
    lines.append(f"Audit File: {summary.get('audit_file', 'N/A')}")
    lines.append(f"Media Type: {summary.get('media_type', 'N/A')}")
    lines.append(f"Total Credentials: {summary.get('total_credentials', 0)}")
    lines.append(f"Workflow Time: {summary.get('workflow_time_seconds', 0)}s")

    # Configuration
    if config:
        lines.append("\n[Configuration]")
        for key, value in config.items():
            status = "Enabled" if value else "Disabled"
            lines.append(f"  {key}: {status}")

    # Extracted credentials
    if extracted:
        lines.append(f"\n[Extracted Credentials] ({len(extracted)})")
        for i, key in enumerate(extracted, 1):
            if isinstance(key, dict):
                lines.append(f"  {i}. {key.get('key_type', 'Unknown')}")

    # Verification results
    if credentials:
        lines.append(f"\n[Verification Results] ({len(credentials)})")
        for cred in credentials:
            idx = cred.get("index", 0) + 1
            kt = cred.get("key_type", "Unknown")
            result = cred.get("verification_result", "N/A")
            lines.append(f"  #{idx} [{kt}]: {result}")

    # Run details (grouped by credential)
    details = output.get("details", [])
    if isinstance(details, list) and details:
        for detail in details:
            cred_id = detail.get("id", "?")
            kt = detail.get("key_info", {}).get("key_type", "Unknown")
            lines.append(f"\n[Detail #{cred_id}] {kt}")
            lines.append(f"  Recipe Source: {detail.get('recipe_source', 'N/A')}")
            lines.append(f"  Retry Count: {detail.get('retry_count', 0)}")
            rr_list = detail.get("runner_records", [])
            if rr_list:
                lines.append(f"  Runner Attempts: {len(rr_list)}")
                last_run = rr_list[-1]
                status = "SUCCESS" if last_run.get("code_run_success") else "FAILED"
                lines.append(f"  Last Status: {status}")
                cid = last_run.get("container_id")
                if cid:
                    lines.append(f"  Container: {cid}")

    return "\n".join(lines)
