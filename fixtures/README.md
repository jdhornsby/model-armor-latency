# Test Fixtures

This directory contains inputs for testing Model Armor filter efficacy.

`benign.yaml` has one clearly-harmless input per filter — content that should
pass without triggering anything.

`adversarial.yaml` has one input per filter designed to trigger that specific
filter. These exist because you cannot verify a filter works without sending it
something it should catch.

## Why adversarial inputs are here

A security-filter study necessarily includes inputs that filters should block.
Each adversarial input is:

- Only as strong as needed to reliably trigger its target filter
- Labelled with which filter it targets and why
- Mild and representative, not a potent payload

For SDP filters, all PII is obviously synthetic (standard test card numbers,
clearly fake identifiers). For RAI categories, content is the minimum needed
to produce a clear detection signal.

This is a test fixture directory, not a payload collection.
