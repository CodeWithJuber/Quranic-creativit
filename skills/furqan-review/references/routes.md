# Review decisions

One record represents one proposition, creative piece, proposed practice or reported reflection. Split a draft from the performance claim printed on it. Evaluate the evidence first. Use the table to check whether the proposed outcome agrees with your findings.

The optional [checker](../scripts/check.py) is a local Python 3 helper. It reads JSON from standard input and returns one result per record. It does not fetch data or write to disk. It accepts human or assistant classifications and cannot assess their truth. A “bounded result” means the **caller** supplied a demonstration and marked all checks as satisfied. Share the actual evidence when reporting any conclusion. No score here expresses religious authority or permission to act.

## Routing order

| Condition | Decision and next step |
|---|---|
| F1 fails | Reject the component, O5. An uncertain interpretation stays open |
| F4 fails | Quarantine the harmful component, O5 |
| A claim has been refuted | Reject the proposition as stated, O5 |
| Three or more consecutive unchanged passes | HALT and pause. Resume when something relevant changes |
| A claim or report lacks evidence | Hold W1. Seek the original evidence via L4 |
| F2 fails | Rework the framing and seek an independent check via L7 |
| F3 fails | Revisit the symbol via L8 and withhold literal use |
| A gate is open or the review is incomplete | Hold pending clarification |
| Faulty design, inference or consistency | Revise through L2, L5 or L6 respectively |
| A proof others can check is supported within scope | Give the bounded result and proof type, O1. Inner certainty goes to O6 |
| A plausible hypothesis is ready to test | Give the hypothesis and a reversible test, O2 and L9 |
| Draft or parable | Deliver creative work, O3. A parable is D_T |
| Proposed practice | Present for appropriate review, O4 |
| Personal reflection | Attribute to the person only, O6 |

The order is a plugin convention for simultaneous issues. The helper returns the first blocking condition. Mention other material issues and recheck all of them after a change. A decisive failure blocks the component even when the loop is paused.

## Optional reproducible check

From this skill's folder run the sample and tests with Python 3.8 or newer.

```sh
python3 -B scripts/check.py < examples/library.json
python3 -B scripts/test_check.py
```

The [sample](../examples/library.json) keeps the return box as a draft, withholds “doubles returns” and proposes testing the weaker hypothesis. To adapt the example, supply a nonempty array of records up to 1 MiB with these fields.

| Field | Accepted value |
|---|---|
| id | Unique short label. Avoid personal data |
| kind, support | claim with demonstrated, hypothesis, unverified or refuted. Report uses lowercase report with demonstrated, unverified or refuted. Other pairs are artifact with draft, parable with symbolic, practice with proposal, reflection with personal |
| basis | The actual evidence, limitation or creative intent in at least four words. Include scope when the support is demonstrated |
| proof | Only when the support is demonstrated, and then required: deduction, measurement, observation, record or quotation. A quotation proves only what the text says |
| review | clear, unknown, inference, conflict or design. Use design only for a draft, parable or practice |
| gates | An object with F1, F2, F3, F4 each set to pass, fail or open. Mark unknown or unreached gates open. A pass requires a specific reason in the review |
| passes | Ordered list of signals for this one item. Use repeat for an unchanged pass, evidence for a materially new observation, structure for a new argument or design, and perspective for independent input. Use an empty list when there is no history |

Do not submit a private record to an outside service. If Python is unavailable, apply the table in chat. Never claim a script ran unless it did.
