"""Compare CPU and accelerator outputs exported as JSON numeric arrays."""
import argparse
import json
import math

def compare(reference, actual, atol=1e-5, rtol=1e-3):
    if not math.isfinite(atol) or not math.isfinite(rtol) or min(atol, rtol) < 0:
        raise ValueError("Invalid tolerance")
    if len(reference) != len(actual) or not reference:
        raise ValueError("Expected nonempty arrays of equal length")
    errors = []
    failures = 0
    for a, b in zip(reference, actual):
        if not math.isfinite(a) or not math.isfinite(b):
            raise ValueError("Nonfinite output")
        error = abs(a-b)
        errors.append(error)
        failures += error > atol + rtol*abs(a)
    return {"count": len(errors), "max_abs_error": max(errors),
            "mean_abs_error": sum(errors)/len(errors), "failures": failures,
            "passed": failures == 0}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference")
    p.add_argument("actual")
    p.add_argument("--atol", type=float, default=1e-5)
    p.add_argument("--rtol", type=float, default=1e-3)
    args = p.parse_args()
    with open(args.reference) as f:
        ref = json.load(f)
    with open(args.actual) as f:
        actual = json.load(f)
    result = compare(ref, actual, args.atol, args.rtol)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
