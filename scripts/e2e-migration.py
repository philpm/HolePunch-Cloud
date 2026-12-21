#!/usr/bin/env python3
"""Rehearse Cloud migration, online backup, local recovery and rollback on synthetic data."""
import base64
import hashlib
import json
import os
import secrets
import socket
import sqlite3
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CENTER = ROOT / 'target/debug/holepunch-center'
DB = 'holepunch.db'


def seed(path, token, caddy):
    # Keep the tunnel disabled so the rehearsal never opens a public gateway.
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
            PRAGMA user_version=2;
            CREATE TABLE settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
            CREATE TABLE clients(id TEXT PRIMARY KEY,name TEXT NOT NULL,token_hash TEXT UNIQUE NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,last_seen INTEGER NOT NULL DEFAULT 0,running INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE tunnels(id TEXT PRIMARY KEY,name TEXT NOT NULL,client_id TEXT NOT NULL REFERENCES clients(id),
                protocol TEXT NOT NULL,local_host TEXT NOT NULL,local_port INTEGER NOT NULL,public_port INTEGER UNIQUE NOT NULL,
                domain TEXT UNIQUE,enabled INTEGER NOT NULL,service_token TEXT NOT NULL);
        """)
        config = dict(public_addr='127.0.0.1:12343', caddy_url=caddy,
                      tls_ask_url=caddy + '/api/v1/tls/check')
        db.executemany('INSERT INTO settings VALUES(?,?)', [
            ('config', json.dumps(config)),
            ('noise_private', base64.b64encode(secrets.token_bytes(32)).decode()),
        ])
        db.execute("INSERT INTO clients(id,name,token_hash) VALUES('old','device',?)",
                   (hashlib.sha256(token.encode()).hexdigest(),))
        db.execute("""INSERT INTO tunnels VALUES('web','legacy','old','web','127.0.0.1',
                   8080,24001,'legacy.example.test',0,?)""", (secrets.token_hex(32),))
        db.commit()


def snapshot(path, version):
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
        assert db.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
        assert db.execute('PRAGMA user_version').fetchone() == (version,)
        settings = dict(db.execute('SELECT key,value FROM settings'))
        legacy = (settings['config'], settings['noise_private'],
                  db.execute('SELECT * FROM clients').fetchall(),
                  db.execute('SELECT * FROM tunnels').fetchall())
        if version == 2:
            assert 'edition' not in settings
            assert not db.execute("SELECT name FROM sqlite_master WHERE name='users'").fetchall()
            return legacy, None
        assert settings['edition'] == 'cloud' and settings['setup_complete'] == 'true'
        assert db.execute('SELECT * FROM client_owners').fetchall() == [('old', 'bootstrap')]
        assert db.execute('SELECT tunnel_id,bps FROM tunnel_limits').fetchall() == [('web', 1_000_000)]
        assert db.execute('SELECT * FROM user_limits').fetchall() == [('bootstrap', 10000, 10000, 1_000_000_000)]
        assert db.execute('SELECT id,role,status,verified FROM users').fetchall() == [('bootstrap', 'admin', 'active', 1)]
        return legacy, (db.execute('SELECT * FROM users').fetchall(),
                        db.execute('SELECT * FROM tunnel_limits').fetchall())


def rehearse(work, reserved):
    source, live, recovered = (work / name for name in ('source', 'live', 'recovered'))
    source.mkdir()
    token = secrets.token_hex(32)
    seed(source / DB, token, f'http://127.0.0.1:{reserved.getsockname()[1]}')
    original = snapshot(source / DB, 2)
    env = {k: v for k, v in os.environ.items() if not k.startswith('HP_') and not k.lower().endswith('_proxy')}
    env.update(HP_ADMIN_TOKEN=secrets.token_hex(32), HP_BOOTSTRAP_EMAIL='admin@example.test',
               HP_BOOTSTRAP_PASSWORD=secrets.token_urlsafe(24), HP_MAIL_OUTBOX=str(work / 'mail'))

    def maintenance(directory, action, archive):
        subprocess.run([CENTER, action, archive], check=True, timeout=20,
                       env=dict(env, HP_DATA_DIR=str(directory)), stdout=subprocess.DEVNULL)

    def start_and_check(directory, archive=None):
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            bind = f'127.0.0.1:{probe.getsockname()[1]}'
        proc = subprocess.Popen([CENTER], env=dict(env, HP_BIND=bind, HP_DATA_DIR=str(directory)),
                                stdout=subprocess.DEVNULL)
        try:
            request = urllib.request.Request(f'http://{bind}/api/v1/client/config',
                                             headers={'Authorization': 'Bearer ' + token})
            http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            deadline = time.monotonic() + 20
            while True:
                try:
                    with http.open(request, timeout=3) as response:
                        assert json.load(response)['client_id'] == 'old'
                    break
                except urllib.error.HTTPError:
                    raise
                except urllib.error.URLError:
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        raise
                    time.sleep(.1)
            if archive:
                maintenance(directory, 'backup', archive)
            return snapshot(directory / DB, 4)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()

    before, after = work / 'legacy.db', work / 'cloud.db'
    maintenance(source, 'backup', before)
    maintenance(live, 'restore', before)
    migrated = start_and_check(live, after)
    assert migrated[0] == original[0]
    maintenance(recovered, 'restore', after)
    env['HP_BOOTSTRAP_PASSWORD'] = secrets.token_urlsafe(24)
    assert start_and_check(recovered) == migrated
    maintenance(live, 'restore', before)
    assert snapshot(live / DB, 2) == snapshot(source / DB, 2) == original
    retained, = live.glob('before-restore-*.db')
    assert snapshot(retained, 4) == migrated
    print('PASS schema 2 to Cloud 4, device authentication, online backup, local restore and rollback')


if __name__ == '__main__':
    (ROOT / 'output').mkdir(mode=0o700, exist_ok=True)
    # Reserve an unlistened loopback port so synchronization cannot reach a real Caddy.
    with tempfile.TemporaryDirectory(dir=ROOT / 'output') as temp, socket.socket() as reserved:
        reserved.bind(('127.0.0.1', 0))
        rehearse(Path(temp), reserved)
