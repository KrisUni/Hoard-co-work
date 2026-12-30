"""One board. Serialize mutations and keep each submitted selection intact."""
import json
import sqlite3
import threading
import uuid

from . import agents


def content(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 50000:
        raise ValueError('Enter between 1 and 50,000 characters.')
    return value.strip()


def coord(value):
    if type(value) not in (int, float) or not -100000 <= value <= 100000:
        raise ValueError('Invalid position.')
    return round(value)


class Board:
    def __init__(self, path, codex=False):
        self.lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.providers = ['Demo'] + (['Codex'] if codex and agents.available()['Codex'] else [])
        with self.db:
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS cards (
                    id TEXT PRIMARY KEY, author TEXT, text TEXT, revision INTEGER, x INTEGER, y INTEGER
                );
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY, agent TEXT, prompt TEXT, inputs TEXT, status TEXT, output TEXT
                );
            """)
            self.db.execute("UPDATE runs SET status='unknown' WHERE status='running'")

    def snapshot(self):
        with self.lock:
            return dict(cards=[dict(row) for row in self.db.execute('SELECT * FROM cards')],
                        runs=[dict(row, inputs=json.loads(row['inputs']))
                              for row in self.db.execute('SELECT * FROM runs')],
                        providers=self.providers)

    def get(self, ref):
        row = self.db.execute('SELECT * FROM cards WHERE id=?', (ref['id'],)).fetchone()
        if not row or row['revision'] != ref['revision']:
            raise ValueError('A card changed. Refresh and check your selection.')
        return dict(row)

    def add(self, text, author, pos):
        key = str(uuid.uuid4())
        self.db.execute('INSERT INTO cards VALUES (?,?,?,1,?,?)',
                        (key, author, text, coord(pos['x']), coord(pos['y'])))
        return key

    def change(self, body):
        action = body['action']
        with self.lock, self.db:
            if action == 'add':
                return self.add(content(body['text']), 'You', body)
            if action in ('move', 'edit', 'remove'):
                card = self.get(body)
                if action == 'move':
                    self.db.execute('UPDATE cards SET x=?, y=? WHERE id=?',
                                    (coord(body['x']), coord(body['y']), card['id']))
                elif action == 'edit':
                    self.db.execute("UPDATE cards SET text=?, revision=revision+1, author='You' WHERE id=?",
                                    (content(body['text']), card['id']))
                else:
                    self.db.execute('DELETE FROM cards WHERE id=?', (card['id'],))
                return card['id']
            if action != 'send' or body['agent'] not in self.providers:
                raise ValueError('Operation unavailable.')
            rid = str(uuid.UUID(body['request']))
            prior = self.db.execute('SELECT output FROM runs WHERE id=?', (rid,)).fetchone()
            if prior:
                return prior['output']
            prompt, agent = content(body['prompt']), body['agent']
            position = dict(x=coord(body['x']), y=coord(body['y']))
            cards = [self.get(ref) for ref in body['inputs']]
            self.db.execute("INSERT INTO runs VALUES (?,?,?,?,'running',NULL)",
                            (rid, agent, prompt, json.dumps(cards)))
        try:
            answer = agents.execute(agent, prompt, cards)
            with self.lock, self.db:
                key = self.add(answer, agent, position)
                self.db.execute("UPDATE runs SET output=?, status='done' WHERE id=?", (key, rid))
                return key
        except Exception:
            with self.lock, self.db:
                self.db.execute("UPDATE runs SET status='failed' WHERE id=?", (rid,))
            raise
