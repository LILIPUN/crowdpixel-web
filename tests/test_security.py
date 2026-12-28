import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'server'))
import app, guard, store


class Security(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(app, 'DB_PATH', tmp + '/test.sqlite3'))
        self.enterContext(patch.dict(os.environ, TURNSTILE_SITE_KEY='', TURNSTILE_SECRET_KEY=''))
        app.initialize()
        store.start(app.connection, lambda *_: None, background=False)

    def test_one_time_window(self):
        with patch.object(guard.time, 'time', return_value=100):
            proof = guard.issue(app.connection)
            with self.assertRaises(ValueError):
                guard.verify(app.connection, proof, 'leads')
        with patch.object(guard.time, 'time', return_value=103):
            guard.verify(app.connection, proof, 'leads')
            with self.assertRaises(ValueError):
                guard.verify(app.connection, proof, 'leads')
            proof = guard.issue(app.connection)
        with self.assertRaises(ValueError):
            guard.verify(app.connection, proof, 'leads')

    def test_challenge_checks_provider_action_and_host(self):
        os.environ['TURNSTILE_SITE_KEY'] = 'example'
        with self.assertRaises(RuntimeError):
            guard.issue(app.connection)
        os.environ['TURNSTILE_SECRET_KEY'] = 'example'
        valid = dict(action='leads', hostname='crowdpixel.es', success=True)
        for override in [{'action':'checkout'}, {'hostname':'example.invalid'}, {'success':False}, {}]:
            with patch.object(guard.time, 'time', return_value=100):
                proof = guard.issue(app.connection) | {'token':'test'}
            response = io.BytesIO(json.dumps(valid | override).encode())
            with patch.object(guard.time, 'time', return_value=104), patch.object(guard, 'urlopen', return_value=response):
                if override:
                    with self.assertRaises(ValueError):
                        guard.verify(app.connection, proof, 'leads')
                else:
                    guard.verify(app.connection, proof, 'leads')

    def test_no_catalogue_amounts(self):
        with patch.object(store,'configured',return_value=True):
            for name in ['availability','plans']:
                self.assertEqual(set(store.api(name,{},'local')) - {'plans','sandbox','limits'}, set())
            with self.assertRaises(ValueError):
                store.api('checkout',{'plan':'SALA','amount':1},'local')
            with patch.object(store,'prices',return_value={'SALA':123}), patch.object(store,'checkout') as checkout:
                store.api('checkout',{'plan':'SALA'},'local')
                checkout.assert_called_once_with({'plan':'SALA','amount':123})

    def test_contacts(self):
        for field, value in [('nombre','a\nb'),('telefono','not a number'),('email','a..b@example.invalid'),
                             ('plan',[]),('empresa','x'*161)]:
            data = dict(email='ana@example.invalid',kind='tariff',privacyAccepted=True)
            data[field] = value
            with self.assertRaises(ValueError):
                app.validate(data)

    def test_only_public_files(self):
        rules = (ROOT/'.dockerignore').read_text().splitlines()
        self.assertEqual(rules[0], '**')
        for rule in rules[1:]:
            self.assertTrue(rule.startswith('!'))
            self.assertNotRegex(rule, r'[?*\[]')
            p = ROOT/rule[1:]
            self.assertTrue(p.is_file() and not p.is_symlink())
            if p.relative_to(ROOT).parts[0] in ('assets','lite','en','discovery'):
                self.assertIn(p.suffix, '.js .css .html .ttf .woff2 .jpg .png .mp4 .webp .txt .ico .xml .webmanifest .vtt'.split())
