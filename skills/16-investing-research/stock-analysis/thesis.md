# Thesis: bull case, bear case, and a record you can test

Contents: Bull and bear cases · The thesis record · After an earnings report · Credits

Mode: guided. The labels in bold are checked by the report lint; keep them exactly.

## Bull and bear cases
- **Bull case:** the two or three facts it rests on, each with its source, and one number that says how good it could be `(est.)`.
- **Bear case:** the same, for how it goes wrong. Write it as carefully as the bull case: name the mechanism (growth slows, margin stalls, the multiple falls to the peers', shares flood in at lock-up) and one number `(est.)`.
- **Biggest risk:** the single thing most likely to cause a permanent loss, in one sentence, without softening.
- **What would change my view:** observable events only: a figure in a named filing, a date, a halt, a sale by a named holder. "If the outlook worsens" is not an event.
Give the bear case the same length as the bull case. If you cannot write a specific bear case, you do not understand the company yet: say so.

## The thesis record
Write one record per position or watched company and add it to the journal file in the working folder as the "Record" of its first entry:
```
Company (TICKER), opened <date>
Thesis: <one sentence>
Pillars: 1) <testable claim> 2) ... (3–5)
Would break it: 1) <observable event> 2) ... (3–5)
Catalysts: <date or "TBD">: <event> ...
Exit triggers: <event> -> <action>
Return if it takes twice as long: <percent a year> (est.)
```
Log every later note as: `<date> · <data point with source> · pillar <n> stronger | weaker | broken · action · conviction high | medium | low`.
Review on the catalyst dates, not when the price moves. Record evidence against the thesis as carefully as evidence for it.

## After an earnings report
1. Results against the company's own previous guidance and against the same quarter a year earlier. Do not quote "consensus" without a named, dated source.
2. Which pillars moved, and why.
3. Updated Fundamentals table (`fundamentals.md`).
4. For a company listed under 24 months: results against the margins and key metrics in its prospectus.
5. Whether an exit trigger fired. If it did, say so first.

## Credits
The record and log fields adapt ideas from anthropics/financial-services, thesis-tracker and catalyst-calendar (Apache License 2.0), and from alirezarezvani/claude-skills (MIT, Copyright (c) 2025 Alireza Rezvani).
