#!/usr/bin/env python3
"""Update individual model JSON files from TOLVYN's public models list.

Each record says only what the list says: a price TOLVYN does not have is null, never 0; the date is the one TOLVYN's
catalogue gives the price (pricing_effective_date, with pricing_effective_source saying where it came from), never the
day of the sync; and no record claims it was verified, because nothing here checks a price against its provider.
"""
import json, sys, os
from datetime import datetime, timezone


def rate(model, key):
    """A price as published: a number, or None when TOLVYN has no price for it."""
    v = model.get(key)
    if v is None or v == '':
        return None
    return float(v)


def day(stamp):
    """The date part of an RFC 3339 time, or None."""
    if not stamp:
        return None
    return str(stamp)[:10]


def main():
    with open(sys.argv[1]) as f:
        data = json.load(f)

    # The public catalogue returns {count, models: [...]}, and it carries
    # deprecated_at. Defensively accept a bare array or {data: [...]} as well.
    if isinstance(data, list):
        models = data
    elif isinstance(data, dict):
        models = data.get('data', data.get('models', []))
    else:
        raise SystemExit(f"unexpected JSON shape: {type(data).__name__}")
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    for model in models:
        provider = model['provider']
        model_id = model['model_id']

        out = {
            'model_id': model_id,
            'provider': provider,
            'display_name': model.get('display_name', model_id),
            'model_family': model.get('model_family'),
            'modality': model.get('modality', 'text'),
            'context_window': model.get('context_window'),
            'pricing': {
                'input_per_mtok': rate(model, 'pricing_input_per_mtok'),
                'output_per_mtok': rate(model, 'pricing_output_per_mtok'),
                'cached_per_mtok': rate(model, 'pricing_cached_per_mtok'),
                'currency': 'USD',
                'unit': 'per_million_tokens'
            },
            'pricing_updated_at': day(model.get('pricing_effective_date')),
            'pricing_effective_source': model.get('pricing_effective_source') or 'unknown',
            'pricing_source': model.get('pricing_source', ''),
            'deprecated': model.get('deprecated_at') is not None,
            'last_synced': now
        }

        path = f'models/{provider}/{model_id}.json'
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            json.dump(out, f, indent=2)
            f.write('\n')
        print(f'Updated {path}')

if __name__ == '__main__':
    main()
