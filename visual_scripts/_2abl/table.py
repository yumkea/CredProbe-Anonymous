import json

# Assume the JSON data is saved in data.json
with open("_2abl/output/ablation_metrics.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Get the four experiments
experiments = data["_meta"]["experiments"]

# Markdown table header
header = [
    "Key Type", "Experiment", "TP", "FP", "TN", "FN", "Err", "ErrAct", "ErrInact",
    "Accuracy", "Precision", "Recall", "F1", "Error Rate", "Avg Time", "Avg Tokens", "Total"
]
md_lines = ["| " + " | ".join(header) + " |", 
            "|-" + "-|-"*(len(header)-1) + "-|"]

# Iterate over each key type and experiment
for key_type in data["by_keytype"]["Full"].keys():
    for exp in experiments:
        metrics = data["by_keytype"][exp][key_type]
        row = [
            key_type,
            exp,
            str(metrics["TP"]),
            str(metrics["FP"]),
            str(metrics["TN"]),
            str(metrics["FN"]),
            str(metrics["Err"]),
            str(metrics["ErrAct"]),
            str(metrics["ErrInact"]),
            f'{metrics["accuracy"]:.2f}',
            f'{metrics["precision"]:.2f}',
            f'{metrics["recall"]:.2f}',
            f'{metrics["f1"]:.2f}',
            f'{metrics["error_rate"]:.2f}',
            f'{metrics["avg_time"]:.2f}',
            f'{metrics["avg_tokens"]:.1f}',
            str(metrics["total"])
        ]
        md_lines.append("| " + " | ".join(row) + " |")

# Output the Markdown table
markdown_table = "\n".join(md_lines)

# Save to file
with open("keytype_metrics.md", "w", encoding="utf-8") as f:
    f.write(markdown_table)

print("Markdown table generated: keytype_metrics.md")