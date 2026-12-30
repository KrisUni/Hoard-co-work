import json
import tempfile
import threading
import unittest
import uuid
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

from server.__main__ import Handler
from server.board import Board


class BoardTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'board.sqlite3'
        self.board = Board(self.path)
        self.addCleanup(self.board.db.close)
        self.change = self.board.change
        note = self.change(dict(action='add', x=0, y=0, text='Original text'))
        self.ref = dict(id=note, revision=1)
        self.request = dict(action='send', request=str(uuid.uuid4()), inputs=[self.ref],
                            agent='Demo', prompt='Summarise', x=350, y=0)

    def test_move_preserves_revision(self):
        self.change(dict(self.ref, action='move', x=12, y=10))
        self.change(self.request)
        card = self.board.snapshot()['runs'][0]['inputs'][0]
        self.assertEqual((card['revision'], card['x']), (1, 12))

    def test_snapshot_survives_edit_and_restart(self):
        self.change(dict(action='add', x=0, y=50, text='Unselected'))
        self.change(self.request)
        self.change(dict(self.ref, action='edit', text='Revised'))
        reopened = Board(self.path)
        self.addCleanup(reopened.db.close)
        state = reopened.snapshot()
        self.assertEqual([x['text'] for x in state['runs'][0]['inputs']], ['Original text'])
        self.assertNotIn('Unselected', state['cards'][-1]['text'])

    def test_stale_selection_is_rejected(self):
        self.change(dict(self.ref, action='edit', text='Revised'))
        with self.assertRaises(ValueError):
            self.change(self.request)
        self.assertEqual(self.board.snapshot()['runs'], [])

    def test_duplicate_request(self):
        self.assertEqual(self.change(self.request), self.change(self.request))
        self.assertEqual(len(self.board.snapshot()['cards']), 2)

    def test_codex_disabled_by_default(self):
        with self.assertRaises(ValueError):
            self.change(dict(self.request, agent='Codex'))

    def test_failed_calls_do_not_replay(self):
        with patch('server.agents.execute', side_effect=OSError) as execute:
            with self.assertRaises(OSError):
                self.change(self.request)
            self.change(self.request)
            execute.assert_called_once()
        self.assertEqual(self.board.snapshot()['runs'][0]['status'], 'failed')

    def test_codex_uses_stdin_and_captures_output(self):
        def fake_run(argv, **kwargs):
            self.assertIn('read-only', argv)
            self.assertIn('Original text', kwargs['input'])
            self.assertNotIn('Original text', ' '.join(argv))
            Path(argv[argv.index('--output-last-message') + 1]).write_text('Answer')
        self.board.providers.append('Codex')
        with patch('server.agents.subprocess.run', side_effect=fake_run):
            self.change(dict(self.request, agent='Codex'))
        self.assertEqual(self.board.snapshot()['cards'][-1]['text'], 'Answer')

    def test_http_round_trip(self):
        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as http:
            http.host = '127.0.0.1:' + str(http.server_port)
            http.token = 'test'
            http.board = self.board
            thread = threading.Thread(target=http.serve_forever)
            thread.start()
            try:
                def request(method, path, headers=None):
                    conn = HTTPConnection(http.host, timeout=3)
                    conn.request(method, path, json.dumps(self.request) if method == 'POST' else None,
                                 headers or {})
                    response = conn.getresponse()
                    result = response.status, response.read()
                    conn.close()
                    return result

                for path in ['/', '/app.js', '/style.css']:
                    self.assertEqual(request('GET', path)[0], 200)
                self.assertEqual(request('GET', '/server/board.py')[0], 404)
                self.assertEqual(request('POST', '/board')[0], 403)
                headers = {'Origin': 'http://' + http.host, 'X-Workspace': http.token}
                self.assertEqual(request('POST', '/board', headers)[0], 200)
                state = json.loads(request('GET', '/board')[1])
                self.assertEqual(state['runs'][0]['status'], 'done')
                self.assertEqual(len(state['cards']), 2)
            finally:
                http.shutdown()
                thread.join()


if __name__ == '__main__':
    unittest.main()
