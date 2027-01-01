"""A T3 Code for the passes to talk to, held in memory: its agent tools at /mcp, its sign-in for agents, and its t3 command.
It answers as T3 v0.1.18 does, as read in its code on 28 and 29 December 2026: a thread's items by position, a read of at
most 30,000 bytes, a message done once Claude has it, a key that only reads, one at approval-required, and one at full
access, which alone may write into his threads. Nothing here reaches the real T3.

    t3 = FakeT3(work)                      # makes a home, an AppData and a Claude folder in work
    t3.thread('cli:one', title='...')      # a thread, idle
    t3.say('cli:one', 'user', 'Hello')     # a message typed in T3; 'mcp' the city's, 'claude' Claude's, 'notice' T3's own
    t3.attach(b'...', 'image.png')         # a file T3 holds; say(..., files=[...]) a message with some, as its own data keeps them
    t3.caps = {'providers': [...]}         # its agents and their models; a thread runs on the Claude its agent names
    t3.env                                 # what a run of the setup script needs in its environment
"""
import base64, hashlib, http.server, json, os, pathlib, sqlite3, sys, threading, time, urllib.parse

ENV_ID = 'env-1234'
PAGE_BYTES = 30000


class FakeT3:
    def __init__(self, work, version='0.1.18'):
        self.work, self.version = pathlib.Path(work), version
        self.home, self.local, self.claude = self.work / 'home', self.work / 'local', self.work / 'Claude-Hooks'
        self.t3home = self.home / '.t3'
        self.garden = self.work / 'Garden planner'
        for d in (self.home / '.claude', self.local, self.claude / 't3', self.t3home / 'bin', self.t3home / 'userdata', self.garden):
            d.mkdir(parents=True, exist_ok=True)
        (self.t3home / 'userdata' / 'environment-id').write_text(ENV_ID + '\n', encoding='utf-8')
        (self.home / '.claude' / 'nullovation-city.json').write_text(json.dumps({'app': 'nullovation-city', 'kind': 'claude-folder', 'folder': str(self.claude)}), encoding='utf-8')
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), LOCALAPPDATA=str(self.local), NULLOVATION_QUIET='1', PYTHONUTF8='1')
        self.env.pop('T3CODE_HOME', None)
        self.threads, self.sessions, self.grants = {}, {}, {}
        self.calls, self.cli, self.signins, self.origins = [], [], [], 0          # tools called, commands run, sign-ins, requests from a web page
        self.refuse, self.n, self.deaf, self.t = {}, 0, False, 0                  # a tool -> why it fails; deaf: Stop does nothing
        self.projects, self.page = [{'id': 'p-g', 'workspaceRoot': str(self.garden)}], 50
        self.uploads = {}                                                         # what T3 was handed: id -> its name, type, size and bytes, once they came
        self.caps = {'providers': []}                                             # its agents and their models, as orchestrator_capabilities lists them
        self.data = self.t3home / 'userdata' / 'statev2.sqlite'
        db = sqlite3.connect(self.data); db.execute('create table orchestration_v2_projection_messages (message_id text, thread_id text, payload_json text)'); db.execute('create table orchestration_v2_projection_subagents (subagent_id text primary key, thread_id text, child_thread_id text, started_at text, completed_at text, payload_json text)'); db.commit(); db.close()
        self.lock = threading.RLock()
        fake = self
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self): fake.get(self)
            def do_POST(self): fake.post(self)
        self.httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.runtime = self.t3home / 'userdata' / 'server-runtime.json'
        cmd = self.work / 'fake_t3_command.py'
        cmd.write_text('''import json, pathlib, sys, urllib.request
if not pathlib.Path(%r).exists():
    print('No running T3 Code server was found.', file=sys.stderr); sys.exit(1)
args = sys.argv[1:]
data = sys.stdin.buffer.read().decode('utf-8') if '-' in args else ''
req = urllib.request.Request('http://127.0.0.1:%d/fake/cli', data=json.dumps({'args': args, 'stdin': data}).encode(), headers={'Content-Type': 'application/json'})
got = json.loads(urllib.request.urlopen(req, timeout=30).read())
sys.stdout.buffer.write((got['out'] + '\\n').encode('utf-8')); print(got['err'], file=sys.stderr); sys.exit(got['code'])
''' % (str(self.runtime), self.port), encoding='utf-8')
        (self.t3home / 'bin' / 't3.cmd').write_text('@echo off\r\n' f'set "T3CODE_HOME={self.t3home}"\r\n' f'"{sys.executable}" "{cmd}" %*\r\nexit /b %ERRORLEVEL%\r\n', encoding='utf-8')
        self.open()

    # ---------- T3 open or closed ----------
    def open(self):
        self.runtime.write_text(json.dumps({'pid': os.getpid(), 'origin': f'http://127.0.0.1:{self.port}', 'serverVersion': self.version}), encoding='utf-8')

    def close(self):
        if self.runtime.exists(): self.runtime.unlink()

    # ---------- its threads ----------
    def now(self):
        """The time as T3 writes it, never the same twice."""
        self.t = max(self.t + 1, int(time.time() * 1000))
        return time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(self.t / 1000)) + '.%03dZ' % (self.t % 1000)

    def thread(self, tid, title='', status='idle', **o):
        t = {'title': title or tid, 'status': status, 'items': [], 'run': 0, 'active': False, 'queue': [], 'requests': {}, 'project': 'p-g', 'background': [],
             'agent': {'instanceId': 'claudeAgent', 'model': 'claude-opus-5-6', 'options': [{'id': 'effort', 'value': 'high'}]}, 'mode': 'full-access', 'settled': False,
             'created': self.now(), 'updated': self.now(), 'pos': 0, **o}
        self.threads[tid] = t
        return t

    def rid(self, tid, n):
        return 'run:thread:' + urllib.parse.quote(tid, safe='') + ':ordinal:' + str(n)

    def turn(self, tid):
        """Claude at work: a turn of its own begins."""
        t = self.threads[tid]
        t.update(run=t['run'] + 1, active=True, status='running', updated=self.now())

    def over(self, tid, status='completed'):
        t = self.threads[tid]
        t.update(active=False, status=status, updated=self.now())

    def attach(self, data, name='image.png', mime='image/png', kind='image'):
        """A file as T3 holds it: its bytes under attachments, by its id."""
        aid = 'att-%04d' % (len(self.uploads) + 1)
        self.uploads[aid] = {'type': kind, 'id': aid, 'name': name, 'mimeType': mime, 'sizeBytes': len(data), 'data': data}
        self.stored(aid)
        return aid

    def stored(self, aid):
        d = self.t3home / 'userdata' / 'attachments'
        d.mkdir(exist_ok=True)
        (d / (aid + '.' + (self.uploads[aid]['name'].rsplit('.', 1)[-1]))).write_bytes(self.uploads[aid]['data'])

    def holds(self, tid, mid, files, refs=()):
        """What T3's own data keeps of a message: its attachments, and the names it gives the ones among the words."""
        d = {'id': mid, 'attachments': [{k: v for k, v in self.uploads[a].items() if k != 'data'} for a in files], 'context': {'records': [{'contextId': c, 'attachmentId': a, 'kind': 'image'} for c, a in refs]}}
        db = sqlite3.connect(self.data)
        db.execute('insert into orchestration_v2_projection_messages values (?, ?, ?)', (mid, tid, json.dumps(d, separators=(',', ':')))); db.commit(); db.close()

    def helper(self, tid, sid, title, prompt='Look it up.', done=False):
        """Another Claude that thread's Claude sent off, in a thread of its own (sub:<sid>), as T3's own data has it; done: it ended."""
        db = sqlite3.connect(self.data)
        if done: db.execute('update orchestration_v2_projection_subagents set completed_at = ? where subagent_id = ?', (self.now(), sid))
        else: db.execute('insert into orchestration_v2_projection_subagents values (?, ?, ?, ?, null, ?)', (sid, tid, 'sub:' + sid, self.now(), json.dumps({'id': sid, 'title': title, 'prompt': prompt})))
        db.commit(); db.close()

    def say(self, tid, who, text, read=True, say=False, sender=None, steps=3, files=(), refs=()):
        """One message, some steps of Claude's before it. who: user (typed in T3), mcp, claude or notice."""
        with self.lock:
            t = self.threads[tid]
            t['pos'] += steps
            n = len(t['items']) + 1
            by, src = {'user': ('user', 'web'), 'mcp': ('agent', 'mcp'), 'claude': ('agent', 'provider'), 'notice': ('agent', 'provider')}[who]
            it = {'position': t['pos'], 'itemId': f'turn-item:{tid}:msg_{n}' + ('%3Athinking%3A1' if say else '%3Atext%3A0'), 'runId': self.rid(tid, max(1, t['run'])), 'messageId': f'message:{tid}:{n}',
                  'createdBy': by, 'creationSource': src, 'type': 'assistant_message' if who == 'claude' else 'user_message', 'status': 'completed' if who == 'claude' or read else 'pending',
                  'title': None, 'text': text, 'updatedAt': self.now(), **({'senderThreadId': sender} if sender else {})}
            t['items'].append(it)
            if files: self.holds(tid, it['messageId'], files, refs)
            t['updated'] = it['updatedAt']
            return it

    def read_all(self, tid):
        """Claude has every message now; T3 marks them done, and says nothing else changed."""
        for i in self.threads[tid]['items']: i['status'] = 'completed'

    def event(self, tid, kind, text, status='completed', title=None):
        """A step of Claude's that is nobody's message: an error, a stop, a notice; only the activity view has it."""
        t = self.threads[tid]
        t['pos'] += 1
        t.setdefault('events', []).append({'position': t['pos'], 'itemId': f'turn-item:{tid}:ev_{t["pos"]}', 'type': kind, 'status': status, 'title': title, 'text': text, 'updatedAt': self.now()})
        t['updated'] = self.now()

    def ask(self, tid, request, questions):
        t = self.threads[tid]
        t['requests'][request] = questions
        t.update(status='waiting', updated=self.now())

    def shell(self, tid):
        t = self.threads[tid]
        run = self.rid(tid, t['run']) if t['run'] else None
        return {'threadId': tid, 'projectId': t['project'], 'title': t['title'], 'status': t['status'], 'latestRunId': run, 'activeRunId': run if t['active'] else None,
                'providerInstanceId': t['agent']['instanceId'] if str(t['agent'].get('instanceId') or '').startswith('claude') else 'claudeAgent',      # the Claude it runs on
                'model': t['agent']['model'], 'runtimeMode': t['mode'], 'itemCount': t['pos'], 'pendingRequestCount': len(t['requests']), 'pendingBackgroundTasks': t['background'], 'settled': t['settled'],
                'createdAt': t['created'], 'updatedAt': t['updated']}

    def read(self, a):
        t = self.threads[a['threadId']]
        most = a.get('maxCharsPerItem', 2000)
        def cut(i, off=0):
            text = i['text'][off:off + most]
            more = off + most < len(i['text'])
            return {**i, 'visibility': 'local', 'sourceThreadId': a['threadId'], 'text': text, 'textTruncated': more, 'nextTextOffset': off + most if more else None}
        if a.get('itemId'):
            return {'thread': self.shell(a['threadId']), 'recentRuns': [], 'items': [cut(i, a.get('textOffset', 0)) for i in t['items'] if i['itemId'] == a['itemId']], 'nextPosition': None, 'hasMore': False}
        whole = sorted(t['items'] + t.get('events', []), key=lambda i: i['position']) if a.get('view') == 'activity' else t['items']
        have = [i for i in whole if i['position'] < a.get('beforePosition', 1 << 60)]
        out, size = [], 0
        for i in reversed(have):
            c = cut(i)
            size += len(json.dumps(c))
            if len(out) >= a.get('limit', 30) or (out and size > PAGE_BYTES): break
            out.insert(0, c)
        first = out[0]['position'] if out else None
        return {'thread': self.shell(a['threadId']), 'recentRuns': [], 'items': out, 'nextPosition': out[-1]['position'] if out else None, 'hasMore': False,
                **({'earlierPosition': first} if out and have[0]['position'] < first else {})}

    def send(self, tid, text, mode, files=()):
        """A message from an agent or the t3 command: it starts an idle thread, joins a turn, or waits in the queue."""
        t = self.threads[tid]
        if t['active'] and mode == 'queue':
            q = {'queuedRunId': self.rid(tid, t['run'] + len(t['queue']) + 1), 'text': text[:1000], 'truncated': len(text) > 1000, 'whole': text}
            t['queue'].append(q); t['updated'] = self.now()
            return {'threadId': tid, 'messageId': 'message:queued:' + str(len(t['queue'])), 'runId': q['queuedRunId'], 'status': 'queued', 'delivery': 'queued'}
        steered = t['active']
        if not steered: self.turn(tid)
        it = self.say(tid, 'mcp', text or '[User attached one or more files without additional text. Respond using the conversation context and the attached files.]', read=not steered, files=files)
        return {'threadId': tid, 'messageId': it['messageId'], 'runId': it['runId'], 'status': 'running', 'delivery': 'steered' if steered else 'started'}

    # ---------- the t3 command ----------
    def command(self, args, data):
        self.cli.append({'args': args, 'stdin': data})
        if args[:3] == ['auth', 'session', 'issue']:
            self.n += 1
            owner, label = 'access:write' in args, args[args.index('--label') + 1] if '--label' in args else ''
            sid, tok = ('own-sess-%d' if owner else 'rd-sess-%d') % self.n, ('own-%d' if owner else 'sup-%d' if 'orchestration:operate' in args else 'rd-%d') % self.n
            self.sessions[sid] = {'token': tok, 'label': label, 'issuedAt': self.now()}
            return 0, json.dumps({'sessionId': sid, 'token': tok, 'expiresAt': '2099-01-01T00:00:00.000Z'}, indent=2), ''
        if args[:3] == ['auth', 'session', 'list']:
            return 0, json.dumps([{'sessionId': k, 'client': {'label': v['label']}, 'issuedAt': v['issuedAt']} for k, v in self.sessions.items()], indent=2), ''
        if args[:3] == ['auth', 'session', 'revoke']:
            self.sessions.pop(args[3], None)
            return 0, 'Revoked.', ''
        if args[:2] == ['thread', 'start']:              # a new thread in a project, by its id or a folder one of them holds, Claude at work on it at once
            folder = pathlib.Path(args[2])
            mine = [q for q in self.projects if q['id'] == args[2]] or [q for q in self.projects if folder == pathlib.Path(q['workspaceRoot']) or pathlib.Path(q['workspaceRoot']) in folder.parents]
            if not mine: return 1, '', 'No T3 Code project matches ' + args[2]
            if 'start' in self.refuse: return 1, '', self.refuse['start']
            self.n += 1
            tid = 'cli:started-%d' % self.n
            opts = [args[i + 1].split('=') for i, x in enumerate(args) if x == '--option']
            agent = {'instanceId': args[args.index('--provider') + 1], 'model': args[args.index('--model') + 1], 'options': [{'id': k, 'value': v} for k, v in opts]} if '--provider' in args else None
            self.thread(tid, args[args.index('--title') + 1] if '--title' in args else '', project=mine[0]['id'], **({'agent': agent} if agent else {}))
            self.turn(tid)
            self.cli[-1]['ok'] = True
            return 0, json.dumps({'threadId': tid, 'projectId': mine[0]['id'], 'runId': self.rid(tid, 1)}), ''
        if args[:2] == ['project', 'add']:
            if 'add' in self.refuse: return 1, '', self.refuse['add']
            title = args[args.index('--title') + 1] if '--title' in args else ''
            self.projects.append({'id': 'p-%d' % (len(self.projects) + 1), 'workspaceRoot': next(a for a in args[2:] if a not in ('--title', title)), **({'title': title} if title else {})})
            return 0, 'Added.', ''
        if args[:2] == ['thread', 'send']:
            if args[2] not in self.threads: return 1, '', 'Thread ' + args[2] + ' was not found.'
            return 0, json.dumps(self.send(args[2], data, 'queue')), ''
        if args[:2] == ['thread', 'configure']:
            if 'configure' in self.refuse: return 1, '', self.refuse['configure']
            opts = [args[i + 1].split('=') for i, x in enumerate(args) if x == '--option']
            sel = {'instanceId': args[args.index('--provider') + 1], 'model': args[args.index('--model') + 1], 'options': [{'id': k, 'value': v == 'true' if v in ('true', 'false') else v} for k, v in opts]}
            self.threads[args[2]].update(agent=sel, updated=self.now())
            return 0, json.dumps(sel), ''
        return 2, '', 'The fake T3 does not know ' + ' '.join(args[:3])

    # ---------- its server ----------
    @staticmethod
    def reply(h, code, body=None, headers=None):
        h.send_response(code)
        for k, v in (headers or {}).items(): h.send_header(k, v)
        data = json.dumps(body).encode() if body is not None else b''
        if body is not None: h.send_header('Content-Type', 'application/json')
        h.send_header('Content-Length', str(len(data))); h.end_headers(); h.wfile.write(data)

    def live(self, tok):
        return any(v['token'] == tok for v in self.sessions.values())

    def get(self, h):
        if h.path == '/.well-known/oauth-protected-resource/mcp':
            return self.reply(h, 200, {'resource': f'http://127.0.0.1:{self.port}/mcp'})
        return self.reply(h, 404, {'error': 'not found'})

    def post(self, h):
        data = h.rfile.read(int(h.headers.get('Content-Length') or 0))
        if h.path.startswith('/upload/'):                                         # the bytes of a file, to the place T3 gave for it: no key asked
            a = self.uploads.get(h.path[8:])
            if not a or a['data'] is not None or len(data) != a['sizeBytes'] or h.headers.get('Origin') is not None: return self.reply(h, 409, {'error': 'attachment'})
            a['data'] = data
            self.stored(a['id'])
            return self.reply(h, 204)
        raw = data.decode()
        if h.path == '/fake/cli':
            d = json.loads(raw)
            with self.lock: code, out, err = self.command(d['args'], d['stdin'])
            return self.reply(h, 200, {'code': code, 'out': out, 'err': err})
        if h.headers.get('Origin') is not None:
            self.origins += 1
            return self.reply(h, 403)
        tok = (h.headers.get('Authorization') or '').replace('Bearer ', '')
        if h.path.startswith('/oauth/mcp/'): return self.sign_in(h, raw, tok)
        if h.path != '/mcp': return self.reply(h, 404, {'error': 'not found'})
        if not self.live(tok): return self.reply(h, 401, {'error': 'invalid_mcp_credential'})
        body = json.loads(raw)
        m, rid = body.get('method'), body.get('id')
        if m == 'initialize': return self.reply(h, 200, {'jsonrpc': '2.0', 'id': rid, 'result': {'protocolVersion': '2025-06-18'}}, {'Mcp-Session-Id': 'mcp-1'})
        if rid is None: return self.reply(h, 202)
        name, args = body['params']['name'], body['params'].get('arguments', {})
        with self.lock:
            self.calls.append((tok, name, args))
            try:
                out, bad = self.tool(tok, name, args), False
            except Exception as e:
                out, bad = {'message': str(e)}, True
        return self.reply(h, 200, {'jsonrpc': '2.0', 'id': rid, 'result': {'content': [{'type': 'text', 'text': json.dumps(out)}], **({'isError': True} if bad else {})}})

    def tool(self, tok, name, a):
        if name in self.refuse: raise ValueError(self.refuse[name])
        tid = a.get('threadId')
        if tid and tid not in self.threads: raise ValueError('The thread was not found.')
        writes = name in ('t3_thread_send', 't3_thread_send_attachments', 't3_thread_launch', 't3_attachment_prepare_upload', 't3_thread_interrupt', 't3_thread_organize') or (name == 't3_pending_request' and a.get('action') == 'respond') or (name == 't3_thread_configure' and a.get('modelSelection'))
        if writes and tok.startswith('rd-'): raise ValueError('This tool changes the environment, and this MCP client was approved for read-only access.')
        if writes and tid and self.threads[tid]['mode'] == 'full-access' and not tok.startswith('full-'):
            raise ValueError(f'Thread "{tid}" runs in full-access/default, above this caller\'s approval-required/default limit.')
        if name == 't3_project_list':
            at, n = a.get('cursor', 0), min(a.get('limit', 20), self.page)
            return {'projects': self.projects[at:at + n], 'nextCursor': at + n if at + n < len(self.projects) else None}
        if name == 't3_attachment_prepare_upload':
            u, aid = a['upload'], 'att-%04d' % (len(self.uploads) + 1)
            if u['type'] == 'image' and u['mimeType'] not in ('image/png', 'image/jpeg', 'image/webp', 'image/gif'): raise ValueError('Unsupported image.')
            self.uploads[aid] = {**u, 'id': aid, 'data': None}
            return {'attachmentId': aid, 'relativeUrl': '/upload/' + aid, 'expiresAt': '2099-01-01T00:00:00.000Z'}
        if name in ('t3_thread_send_attachments', 't3_thread_launch'):
            files = [x['id'] for x in a.get('attachments') or []]
            if not files or len(files) > 8 or any(self.uploads.get(x['id'], {}).get('data') is None or set(x) != {'type', 'id', 'name', 'mimeType', 'sizeBytes'} for x in a['attachments']): raise ValueError('The attachments were not uploaded.')
        if name == 't3_thread_launch':
            if a['projectId'] not in [p['id'] for p in self.projects] or not a.get('message'): raise ValueError('The project was not found.')
            tid = 'mcp:new-%d' % (len(self.threads) + 1)
            self.thread(tid, a.get('title', ''), project=a['projectId'], **({'agent': a['modelSelection']} if a.get('modelSelection') else {}))
            return {'threadId': tid, 'runId': self.send(tid, a['message'], 'auto', files)['runId'], 'status': 'running'}
        if name == 't3_thread_list': return {'threads': [self.shell(t) for t in sorted(self.threads, key=lambda t: self.threads[t]['updated'], reverse=True) if not self.threads[t].get('unlisted')], 'nextCursor': None}
        if name == 't3_thread_read': return self.read(a)
        if name == 'orchestrator_capabilities': return self.caps
        t = self.threads[tid]
        if name == 't3_queue':
            q = [{k: v for k, v in x.items() if k != 'whole'} for x in t['queue']]
            return {'items': q, 'nextCursor': None} if a['action'] == 'list' else next({**x, 'text': x['whole'], 'truncated': False} for x in t['queue'] if x['queuedRunId'] == a['queuedRunId'])
        if name == 't3_pending_request':
            if a['action'] == 'list': return {'requestIds': list(t['requests'])}
            if a['action'] == 'read': return {'requestId': a['requestId'], 'questions': t['requests'][a['requestId']]}
            t['requests'].pop(a['requestId']); t.update(status='running' if t['active'] else 'idle', updated=self.now())
            t['answers'] = a['answers']
            return {'sequence': 1}
        if name == 't3_thread_configure':
            return {'threadId': tid, 'modelSelection': t['agent'], 'runtimeMode': t['mode'], 'interactionMode': 'default'}
        if name == 't3_thread_send': return self.send(tid, a['message'], a.get('mode') or 'auto')
        if name == 't3_thread_send_attachments': return {k: v for k, v in self.send(tid, a.get('message') or '', 'auto', files).items() if k != 'delivery'}
        if name == 't3_thread_interrupt':
            if not self.deaf: self.over(tid, 'interrupted'); t['background'] = []
            return {'threadId': tid, 'runId': None, 'status': 'interrupt_requested'}
        if name == 't3_thread_organize':
            t.update(settled=a['action'] == 'settle', updated=self.now())
            return {'sequence': 2}
        raise ValueError('Unknown tool ' + name)

    def sign_in(self, h, raw, tok):
        """T3's sign-in for agents: a client registers, the owner's session approves it with its csrf token and PKCE."""
        step = h.path.rsplit('/', 1)[1]
        self.signins.append(step)
        if step == 'register':
            b = json.loads(raw)
            return self.reply(h, 201, {'client_id': 'cid-' + b['client_name'], 'redirect_uris': b['redirect_uris']})
        if step in ('approval', 'decision'):
            b = json.loads(raw)
            if not tok.startswith('own-') or not self.live(tok): return self.reply(h, 401, {'error': 'no session'})
            if step == 'approval': return self.reply(h, 200, {'clientName': 'x', 'csrfToken': 'csrf-' + tok})
            d, a = b['decision'], b['authorization']
            if d.get('csrfToken') != 'csrf-' + tok or d.get('_tag') != 'browser-session': return self.reply(h, 400, {'message': 'bad decision'})
            code = 'code-%d' % (len(self.grants) + 1)
            self.grants[code] = {'challenge': a['code_challenge'], 'access': d['access'], 'client': a['client_id'], 'redirect': a['redirect_uri']}
            return self.reply(h, 200, {'redirectTo': a['redirect_uri'] + '?' + urllib.parse.urlencode({'code': code, 'state': a['state']})})
        f = {k: v[0] for k, v in urllib.parse.parse_qs(raw).items()}
        g = self.grants.get(f.get('code'))
        if not g or base64.urlsafe_b64encode(hashlib.sha256(f.get('code_verifier', '').encode()).digest()).decode().rstrip('=') != g['challenge']: return self.reply(h, 400, {'error': 'invalid_grant'})
        self.n += 1
        t = ('full-%d' if g['access'] == 'full-access' else 'sup-%d') % self.n
        self.sessions['mcp-sess-%d' % self.n] = {'token': t, 'label': g['client'][4:], 'issuedAt': self.now()}
        return self.reply(h, 200, {'access_token': t, 'token_type': 'Bearer'})
