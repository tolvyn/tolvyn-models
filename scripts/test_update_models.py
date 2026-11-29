"""Tests for update_models.py, standard library only. Run from the repository root:

    python3 -m unittest discover -s scripts -p 'test_*.py'

The feed below is the shape of TOLVYN's public models list (/v1/public/models): a price is a decimal string or null,
and each model carries pricing_effective_date and pricing_effective_source.
"""
import importlib.util
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('update_models', os.path.join(HERE, 'update_models.py'))
update_models = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(update_models)

FEED = {'count': 3, 'models': [
    {'provider': 'google', 'model_id': 'gemini-embedding-001', 'display_name': 'Gemini Embedding', 'modality': 'embedding',
     'pricing_input_per_mtok': '0.150000', 'pricing_output_per_mtok': None, 'pricing_cached_per_mtok': None,
     'context_window': None, 'deprecated_at': None,
     'pricing_effective_date': '2026-11-08T10:00:00Z', 'pricing_effective_source': 'operator_update'},
    {'provider': 'openai', 'model_id': 'gpt-4o', 'display_name': 'GPT-4o', 'modality': 'text',
     'pricing_input_per_mtok': '2.500000', 'pricing_output_per_mtok': '10.000000', 'pricing_cached_per_mtok': '1.250000',
     'context_window': 128000, 'deprecated_at': None,
     'pricing_effective_date': '2026-06-12T00:00:00Z', 'pricing_effective_source': 'row_created'},
    {'provider': 'deepseek', 'model_id': 'deepseek-flash', 'display_name': 'DeepSeek Flash', 'modality': 'text',
     'pricing_input_per_mtok': '0.300000', 'pricing_output_per_mtok': '1.200000', 'pricing_cached_per_mtok': '0.006000',
     'context_window': None, 'deprecated_at': None},
]}


def sync(feed):
    """Runs update_models.main() on feed in a scratch directory; returns {model_id: the written record}."""
    d = tempfile.mkdtemp()
    src = os.path.join(d, 'feed.json')
    with open(src, 'w') as f:
        json.dump(feed, f)
    cwd, argv = os.getcwd(), sys.argv
    try:
        os.chdir(d)
        sys.argv = ['update_models.py', src]
        update_models.main()
    finally:
        os.chdir(cwd)
        sys.argv = argv
    out = {}
    for m in feed['models']:
        with open(os.path.join(d, 'models', m['provider'], m['model_id'] + '.json')) as f:
            out[m['model_id']] = json.load(f)
    return out


class UpdateModels(unittest.TestCase):
    def test_a_missing_price_is_null_never_zero(self):
        p = sync(FEED)['gemini-embedding-001']['pricing']
        self.assertEqual(p['input_per_mtok'], 0.15)
        self.assertIsNone(p['output_per_mtok'], 'a price TOLVYN does not have was published as a number')
        self.assertIsNone(p['cached_per_mtok'], 'a price TOLVYN does not have was published as a number')

    def test_a_price_tolvyn_has_is_published_as_it_is(self):
        p = sync(FEED)['gpt-4o']['pricing']
        self.assertEqual((p['input_per_mtok'], p['output_per_mtok'], p['cached_per_mtok']), (2.5, 10.0, 1.25))

    def test_no_model_is_marked_verified(self):
        for model_id, m in sync(FEED).items():
            self.assertNotIn('tolvyn_verified', m, f'{model_id} carries a verified flag no check sets')

    def test_the_date_is_the_catalogues_not_the_syncs(self):
        out = sync(FEED)
        self.assertEqual(out['gemini-embedding-001']['pricing_updated_at'], '2026-11-08')
        self.assertEqual(out['gemini-embedding-001']['pricing_effective_source'], 'operator_update')
        self.assertEqual(out['gpt-4o']['pricing_updated_at'], '2026-06-12')
        self.assertEqual(out['gpt-4o']['pricing_effective_source'], 'row_created')

    def test_a_model_with_no_date_says_so(self):
        m = sync(FEED)['deepseek-flash']
        self.assertIsNone(m['pricing_updated_at'], 'a date was published for a model the catalogue gave none')
        self.assertEqual(m['pricing_effective_source'], 'unknown')


if __name__ == '__main__':
    unittest.main()
