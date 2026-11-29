# TOLVYN Models

[![Models](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Ftolvyn%2Ftolvyn-models%2Fmain%2Findex.json&query=%24.models.length&label=models&color=blue)](https://github.com/tolvyn/tolvyn-models)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)
[![Sync](https://img.shields.io/github/actions/workflow/status/tolvyn/tolvyn-models/sync.yml?label=daily%20sync)](https://github.com/tolvyn/tolvyn-models/actions/workflows/sync.yml)
[![Maintained by TOLVYN](https://img.shields.io/badge/maintained%20by-TOLVYN-orange)](https://tolvyn.io)

Open-source AI model pricing database. Apache 2.0.

Maintained by [TOLVYN](https://tolvyn.io) — the control and evidence layer for AI spend.

## What this is

TOLVYN's model price catalogue, published as open data. Once a day a job copies the prices TOLVYN's
catalogue records, from its public models list, into this repository. That job copies; it does not check a price
against the provider's page.

Each price was set in TOLVYN's catalogue by a TOLVYN operator, from a provider's pricing page or from a public
community price file. This data does not yet say which, for each price. Check the provider's own page before relying
on a price.

## Why open source?

AI pricing changes frequently. Wrong pricing data costs companies money.
We open-source our pricing database so the whole community benefits.

## Structure

```
models/{provider}/{model_id}.json — one file per model
index.json                        — all models in one file for easy consumption
```

## Usage

### Direct JSON
```bash
curl https://raw.githubusercontent.com/tolvyn/tolvyn-models/main/index.json
```

### In your code
```js
const models = await fetch('https://raw.githubusercontent.com/tolvyn/tolvyn-models/main/index.json').then(r => r.json())
const gpt4o = models.models.find(m => m.model_id === 'gpt-4o')
console.log(gpt4o.pricing.input_per_mtok) // 2.50
```

## Model JSON schema

```json
{
  "model_id": "gpt-4o",
  "provider": "openai",
  "display_name": "GPT-4o",
  "model_family": "gpt-4o",
  "modality": "text",
  "context_window": 128000,
  "pricing": {
    "input_per_mtok": 2.50,
    "output_per_mtok": 10.00,
    "cached_per_mtok": 1.25,
    "currency": "USD",
    "unit": "per_million_tokens"
  },
  "pricing_updated_at": "2026-06-12",
  "pricing_effective_source": "row_created",
  "pricing_source": "",
  "deprecated": false,
  "last_synced": "2026-11-29T04:00:00Z"
}
```

- `pricing.*_per_mtok`: USD per million tokens, as TOLVYN's catalogue records it. `null` where TOLVYN has no price
  for that rate; a missing price is never written as `0`.
- `pricing_updated_at`: the date TOLVYN's catalogue last changed this model's price, or added the model;
  `pricing_effective_source` says which (`operator_update`, `pricing_change`, `row_created`, or `unknown`, with no
  date). It is not the date the price was checked against the provider.
- `pricing_source`: a label where the catalogue has one; usually empty.
- `last_synced`: when this file was last written.
- There is no verified flag. Nothing here records when a price was last checked against its provider's page, so no
  record claims it was.

## Current models

`index.json` is the list: the badge above counts it. This README carries no prices, so it cannot fall behind.

## How current it is

- The job runs once a day and writes `last_synced` on every record and `generated_at` on `index.json`.
- A change TOLVYN's catalogue makes reaches this repository at the next run.
- A price is only as right as TOLVYN's catalogue. Report a wrong one as the next section says.

## Contributing

Price corrections come by issue or email to founder@tolvyn.io, not by pull request: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache 2.0 — free to use commercially. Attribution appreciated but not required.

---

Built with ❤️ by [TOLVYN](https://tolvyn.io)
