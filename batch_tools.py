"""Plan validated batches without writing or publishing any records."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from open_tools import validate

def plan_batches(data, size=20):
    if type(size) is not int or not 1 <= size <= 1000:
        raise ValueError("size must be an integer from 1 to 1000")
    report = validate(data)
    if not report["valid"]:
        return {"valid": False, "validation": report, "batches": []}
    batches = []
    for offset in range(0, len(data), size):
        records = data[offset:offset + size]
        payload = json.dumps(records, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False)
        batches.append({"number": len(batches) + 1,
                        "count": len(records),
                        "ids": [record["id"] for record in records],
                        "sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest()})
    return {"valid": True, "count": len(data), "batches": batches}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--size", type=int, default=20)
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        report = plan_batches(data, args.size)
    except (OSError, UnicodeError, ValueError, TypeError) as exc:
        print(json.dumps({"valid": False, "error": type(exc).__name__}))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    sys.exit(main())
