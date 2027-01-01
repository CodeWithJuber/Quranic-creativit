"""Check the routing of explicit review records. This is not a truth classifier."""
import json
import sys

GATES = ("F1", "F2", "F3", "F4")
CLAIMS = ("claim", "report")
DESIGNS = ("artifact", "parable", "practice")
RULES = {"claim": ("demonstrated", "hypothesis", "unverified", "refuted"),
         "report": ("demonstrated", "unverified", "refuted"),
         "artifact": ("draft",), "parable": ("symbolic",),
         "practice": ("proposal",), "reflection": ("personal",)}
REQUIRED = {"id", "kind", "support", "basis", "review", "gates", "passes"}
# A demonstrated record also names how others can check it. Inner certainty is a reflection.
PROOFS = ("deduction", "measurement", "observation", "record", "quotation")
MIN_BASIS_WORDS = 4


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "duplicate JSON key")
        obj[key] = value
    return obj


def check(record):
    require(isinstance(record, dict), "each record must be an object")
    needed = REQUIRED | {"proof"} if record.get("support") == "demonstrated" else REQUIRED
    require(set(record) == needed, "this record needs exactly " + ", ".join(sorted(needed)))
    for k in ("id", "kind", "support", "basis", "review"):
        require(isinstance(record[k], str) and record[k].strip(), "missing " + k)
    require(len(record["basis"].split()) >= MIN_BASIS_WORDS,
            "basis must describe the evidence, limit or intent in at least %d words" % MIN_BASIS_WORDS)
    kind, support = record["kind"], record["support"]
    require(kind in RULES and support in RULES[kind], "kind and support disagree")
    require(support != "demonstrated" or record["proof"] in PROOFS,
            "proof must be one of " + ", ".join(PROOFS))
    review = record["review"]
    require(review in ("clear", "inference", "conflict", "design", "unknown"), "unknown review")
    require(review != "design" or kind in DESIGNS, "use design for a draft or practice")
    gates = record["gates"]
    require(isinstance(gates, dict) and set(gates) == set(GATES),
            "supply F1, F2, F3 and F4, using open if not assessed")
    require(all(g in ("pass", "fail", "open") for g in gates.values()), "invalid gate status")
    require(isinstance(record["passes"], list), "passes must be an array")
    count = 0
    for signal in record["passes"]:
        require(signal in ("repeat", "evidence", "structure", "perspective"), "unknown pass")
        count = count + 1 if signal == "repeat" else 0

    def outcome(decision, reason, tag=None, output=None, loop=None):
        return dict(id=record["id"], decision=decision, reason=reason, disposition=tag,
                    output=output, loop=loop, unchanged=count)

    if gates["F1"] == "fail":
        return outcome("reject", "F1", "D_M", "O5")
    if gates["F4"] == "fail":
        return outcome("quarantine", "F4", "D_M", "O5")
    if support == "refuted":
        return outcome("reject", "refuted", "D_M", "O5")
    if count >= 3:
        return outcome("pause", "HALT", "D_M")
    if support == "unverified":
        return outcome("hold", "W1", "D_M", loop="L4")
    if gates["F2"] == "fail":
        return outcome("revise", "F2", loop="L7")
    if gates["F3"] == "fail":
        return outcome("reinterpret", "F3", loop="L8")
    for gate in GATES:
        if gates[gate] == "open":
            return outcome("hold", gate, "D_M")
    if review == "unknown":
        return outcome("hold", "incomplete review", "D_M", loop="L4")
    if review != "clear":
        repair = {"design": "L2", "inference": "L5", "conflict": "L6"}
        return outcome("revise", review, loop=repair[review])
    if kind in CLAIMS:
        if support == "hypothesis":
            return outcome("test", "limited evidence", "D_Z", "O2", "L9")
        return outcome("bounded result", "given " + record["proof"], "D_Q", "O1")
    if kind == "reflection":
        return outcome("personal only", "self-report", output="O6")
    if kind == "practice":
        return outcome("propose", "practice", output="O4", loop="L9")
    return outcome("draft", kind, "D_T" if kind == "parable" else None, "O3", "L9")


def assess(records):
    require(isinstance(records, list) and records, "provide a nonempty JSON array")
    results, seen = [], set()
    for i, record in enumerate(records, 1):
        try:
            result = check(record)
            identifier = result["id"].strip()
            require(identifier not in seen, "duplicate id")
            seen.add(identifier)
            results.append(result)
        except ValueError as err:
            raise ValueError("record %d: %s" % (i, err)) from None
    return {"scope": "Routing of supplied assessments only. No evidence was authenticated.",
            "results": results}


def main():
    try:
        raw = sys.stdin.buffer.read(1048577)
        require(len(raw) <= 1048576, "input exceeds 1 MiB")
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        print(json.dumps(assess(data), indent=2, ensure_ascii=False))
    except (ValueError, RecursionError) as err:
        print("Invalid review: " + str(err), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
