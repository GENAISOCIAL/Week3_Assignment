# parse.py
import json

LABELS = [
    "Concerned Department", "Concerned District", "Organisation Name",
    "Scheme Title/Name", "Associated Scheme", "Sponsered By",
    "Funding Pattern", "Beneficiaries", "Types of Benefits",
    "Eligibility criteria", "Income", "Age From", "Age To",
    "Community", "How To avail", "Validity of the Scheme",
    "Introduced On", "Description", "Scheme Type", "Uploaded File",
    "Content owned and Maintained by",
]
LABEL_MAP = {l.lower(): l for l in LABELS}

data = json.load(open("schemes.json", encoding="utf-8"))
parsed = []

for item in data:
    lines = [l.strip() for l in item["text"].split("\n") if l.strip()]
    if "Concerned Department:" in lines:
        lines = lines[lines.index("Concerned Department:"):]

    record = {"url": item["url"]}
    current = None
    for line in lines:
        label = line.rstrip(":").strip()
        if line.endswith(":") and label.lower() in LABEL_MAP:
            current = LABEL_MAP[label.lower()]
            record[current] = ""
        elif current:
            record[current] = (record[current] + " " + line).strip()

    # footer thevai illa
    record.pop("Content owned and Maintained by", None)
    record.pop("Uploaded File", None)
    parsed.append(record)

json.dump(parsed, open("parsed.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
print("Parsed:", len(parsed))
print(json.dumps(parsed[0], indent=2, ensure_ascii=False))