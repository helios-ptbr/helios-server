"""Apoio para refazer as imagens do manual: Chrome por CDP (porta 9222, aba nova em contexto isolado). Veja o LEIAME.md."""
import base64, json, os, re, sys, time, urllib.request
from urllib.parse import urlencode

import websocket

B = 'https://votacao.exemplo.br'   # o nome só existe pelo proxy_exemplo.py, que leva tudo à instância local
CDP = 'http://127.0.0.1:9222'
PROXY = os.environ.get('PROXY', 'http://127.0.0.1:3128')
MP = 'http://127.0.0.1:8025'       # API do Mailpit: não aparece em imagem, pode ser o endereço local
FATOR = 2                          # deviceScaleFactor das capturas
OUT = os.environ.get('OUT_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'saida', 'brutas')  # fora do git
os.makedirs(OUT, exist_ok=True)
_testado = False


def _contexto(br, proxy=True):
    p = {'disposeOnDetach': True}
    if proxy:
        p.update({'proxyServer': PROXY, 'proxyBypassList': '<-loopback>'})
    return p


def teste_proxy():
    """Aborta tudo se o Chrome não estiver passando pelo proxy: votacao.exemplo.br chega à nossa instância e
    exemplo.br e example.com são recusados."""
    global _testado
    if _testado:
        return
    _testado = True
    a = Aba(testar=False)
    try:
        r = {}
        for url in ('https://votacao.exemplo.br/', 'https://exemplo.br/', 'https://example.com/'):
            e = a.cmd('Page.navigate', {'url': url}).get('errorText')
            a.esperar_carregar(8)
            r[url] = (e, a.js('document.title'), a.js('location.href'))
            print('teste proxy', url, '->', r[url], flush=True)
        ok = (r['https://votacao.exemplo.br/'][0] is None and 'Helios' in r['https://votacao.exemplo.br/'][1]
              and r['https://exemplo.br/'][0] and r['https://example.com/'][0])
        if not ok:
            sys.exit('TESTE DO PROXY FALHOU: não capturo nada. Veja tools/imagens_manual/LEIAME.md')
        print('teste proxy: OK', flush=True)
    finally:
        a.fechar()


class Aba:
    def __init__(self, testar=True):
        if testar:
            teste_proxy()
        v = json.load(urllib.request.urlopen(CDP + '/json/version'))
        self.br = websocket.create_connection(v['webSocketDebuggerUrl'], timeout=90, suppress_origin=True)
        self._id = 0
        self.log = []
        self.dialogos = []
        r = self._br('Target.createBrowserContext', _contexto(self.br))
        self.ctx = r['browserContextId']
        r = self._br('Target.createTarget', {'url': 'about:blank', 'browserContextId': self.ctx})
        r = self._br('Target.attachToTarget', {'targetId': r['targetId'], 'flatten': True})
        self.sid = r['sessionId']
        for d in ('Page', 'Runtime', 'Network'):
            self.cmd(d + '.enable')
        self.cmd('Security.setIgnoreCertificateErrors', {'ignore': True})

    def _send(self, method, params, sid=None):
        self._id += 1
        m = {'id': self._id, 'method': method, 'params': params or {}}
        if sid:
            m['sessionId'] = sid
        self.br.send(json.dumps(m))
        return self._id

    def _wait(self, i):
        while True:
            m = json.loads(self.br.recv())
            if m.get('id') == i:
                if 'error' in m:
                    raise RuntimeError(str(m['error']))
                return m.get('result', {})
            mt = m.get('method', '')
            if mt in ('Runtime.exceptionThrown', 'Network.loadingFailed'):
                self.log.append(m)
            if mt == 'Page.javascriptDialogOpening':
                self.dialogos.append(m['params'].get('message'))
                self._send('Page.handleJavaScriptDialog', {'accept': True}, self.sid)

    def _br(self, method, params=None):
        return self._wait(self._send(method, params))

    def cmd(self, method, params=None):
        return self._wait(self._send(method, params, self.sid))

    def js(self, expr):
        r = self.cmd('Runtime.evaluate', {'expression': expr, 'returnByValue': True, 'awaitPromise': True})
        if 'exceptionDetails' in r:
            raise RuntimeError(str(r['exceptionDetails'])[:300])
        return r['result'].get('value')

    def esperar_carregar(self, t=30):
        fim = time.time() + t
        while time.time() < fim:
            try:
                if self.js('document.readyState') == 'complete':
                    return
            except RuntimeError:
                pass
            time.sleep(0.2)

    def ir(self, url, espera=1.0):
        self.cmd('Page.navigate', {'url': url})
        self.esperar_carregar()
        time.sleep(espera)

    def texto(self):
        return self.js('document.body.innerText')

    def vis(self, a=0, n=700):
        return re.sub(r'\s+', ' ', self.texto())[a:a + n]

    def url(self):
        return self.js('location.href')

    def clique(self, txt):
        return self.js("""(()=>{const t=%s;const e=[...document.querySelectorAll('input,button,a')].filter(x=>x.offsetParent&&((x.value||x.textContent||'').trim().toLowerCase().startsWith(t.toLowerCase())))[0];if(!e)return false;e.click();return true})()""" % json.dumps(txt))

    def fechar(self):
        try:
            self._br('Target.disposeBrowserContext', {'browserContextId': self.ctx})
        finally:
            self.br.close()


def fetch(a, url, method='GET', body=None):
    opts = {'method': method, 'credentials': 'same-origin'}
    if body is not None:
        opts['headers'] = {'Content-Type': 'application/x-www-form-urlencoded'}
        opts['body'] = body
    js = f"""(async()=>{{const r=await fetch({json.dumps(url)},{json.dumps(opts)});const t=await r.text();return JSON.stringify([r.status,r.url,t]);}})()"""
    return json.loads(a.js(js))


def uuid_de(a, short):
    st, url, _ = fetch(a, f'{B}/helios/e/{short}')
    return url.rstrip('/').split('/')[-2] if '/elections/' in url else None


def tok(a):
    return a.js("(window.CSRF_TOKEN)||document.querySelector('input[name=csrf_token]')?.value||''")


def post(a, pagina, caminho, dados=None):
    a.ir(B + pagina, 0.5)
    d = {'csrf_token': tok(a)}
    d.update(dados or {})
    return fetch(a, B + caminho, 'POST', urlencode(d))


def senhas(short):
    d = json.load(urllib.request.urlopen(MP + '/api/v1/messages?limit=200'))
    r = {}
    for m in d['messages']:
        t = json.load(urllib.request.urlopen(MP + '/api/v1/message/' + m['ID']))['Text']
        l = re.search(r'ID do eleitor: (\S+)\s+Sua senha: (\S+)', t)
        e = re.search(r'/e/([^/]+)/vote', t)
        if l and e and e.group(1) == short:
            r.setdefault(l.group(1), l.group(2))
    if not r:
        sys.exit('nenhuma senha achada no Mailpit para %s: confira o nome curto e se os e-mails chegaram' % short)
    return r


def alice(login='alice'):
    a = Aba()
    a.ir(B + '/auth/password/login', 1)
    a.js("(()=>{const f=document.forms[0];f.username.value=%s;f.password.value='alice-senha-1';f.querySelector('[type=submit]').click()})()" % json.dumps(login))
    a.esperar_carregar()
    time.sleep(1.5)
    return a


def tamanho(a, w, h):
    a.cmd('Emulation.setDeviceMetricsOverride', {'width': w, 'height': h, 'deviceScaleFactor': FATOR, 'mobile': False})
    time.sleep(0.4)


_JS_CAIXA = """(()=>{
 const B=r=>[Math.round(r.left+scrollX),Math.round(r.top+scrollY),Math.round(r.right+scrollX),Math.round(r.bottom+scrollY)];
 const tipo=%s, v=%s, n=%d;
 const pega=l=>n<0?l[l.length+n]:l[n];
 if(tipo=='ctl'){const t=v.toLowerCase();const e=pega([...document.querySelectorAll('input,button,a')].filter(x=>x.offsetParent&&((x.value||x.textContent||'').trim().toLowerCase().startsWith(t))));return e?B(e.getBoundingClientRect()):null}
 if(tipo=='btn'){const t=v.toLowerCase();const e=pega([...document.querySelectorAll('input,button,a')].filter(x=>x.offsetParent&&((x.value||x.textContent||'').toLowerCase().includes(t))));return e?B(e.getBoundingClientRect()):null}
 if(tipo=='blk'){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let t;while(t=w.nextNode()){if(t.textContent.includes(v)&&t.parentElement.getClientRects().length){const e=t.parentElement.closest('p,div,li,td');return B(e.getBoundingClientRect())}}return null}
 if(tipo=='sel'){const e=pega([...document.querySelectorAll(v)].filter(x=>x.offsetParent));return e?B(e.getBoundingClientRect()):null}
 if(tipo=='txt'){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let k=0,t;while(t=w.nextNode()){const i=t.textContent.indexOf(v);if(i>=0&&t.parentElement.getClientRects().length){if(k++<n)continue;const r=document.createRange();r.setStart(t,i);r.setEnd(t,i+v.length);return B(r.getBoundingClientRect())}}return null}
 return null})()"""


def _caixa(a, tipo, valor, n=0):
    if tipo == 'uni':  # união das caixas de várias partes: valor = [(tipo, valor), ...]
        cs = [_caixa(a, x[0], x[1], x[3] if len(x) > 3 else 0) for x in valor]
        if any(c is None for c in cs):
            return None
        return [min(c[0] for c in cs), min(c[1] for c in cs), max(c[2] for c in cs), max(c[3] for c in cs)]
    return a.js(_JS_CAIXA % (json.dumps(tipo), json.dumps(valor), n))


def medir(a, itens):
    """Mede, em pixels da página, as caixas que o `anotar.py` marca na imagem.

    Cada item é (tipo, valor, lado, n): tipo 'ctl' (botão, link ou campo que começa com o texto), 'sel' (seletor CSS),
    'txt' (trecho de texto) ou 'uni' (união de várias partes); lado é onde fica o círculo ('e', 'a', 'b' ou 'd');
    n escolhe a ocorrência (0 é a primeira, -1 é a última). Devolve [[x0, y0, x1, y1, número, lado], ...]."""
    marcas = []
    for i, it in enumerate(itens, 1):
        tipo, valor = it[0], it[1]
        lado = it[2] if len(it) > 2 else 'e'
        n = it[3] if len(it) > 3 else 0
        c = _caixa(a, tipo, valor, n)
        if c is None:
            raise RuntimeError('não achei a caixa %d: %r' % (i, it[:2]))
        marcas.append(c + [i, lado])
    return marcas


def foto(a, nome, w=1085, h=805, cheia=False, caixas=None):
    a.cmd('Emulation.setScrollbarsHidden', {'hidden': True})
    tamanho(a, w, h)
    if cheia:
        alt = a.js('Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)')
        tamanho(a, w, max(h, alt))
        time.sleep(0.4)
        alt2 = a.js('Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)')
        if alt2 > max(h, alt):
            tamanho(a, w, alt2)
    if caixas is None:
        from marcas import CAIXAS
        caixas = CAIXAS.get(nome)
    if caixas:
        marcas = medir(a, caixas)
        arq = f'{OUT}/caixas.json'
        todas = json.load(open(arq)) if os.path.exists(arq) else {}
        todas[nome + '.png'] = {'fator': FATOR, 'marcas': marcas}
        json.dump(todas, open(arq, 'w'), ensure_ascii=False, indent=1)
        print('caixas', nome, marcas, flush=True)
    d = a.cmd('Page.captureScreenshot', {'format': 'png'})['data']
    open(f'{OUT}/{nome}.png', 'wb').write(base64.b64decode(d))
    a.cmd('Emulation.setScrollbarsHidden', {'hidden': False})
    tamanho(a, w, h)
    print('foto', nome, flush=True)


def preencher(a, campos):
    """Preenche o campo VISÍVEL de cada nome (a página de questões tem formulários de edição escondidos)."""
    a.js("""(()=>{const c=%s;for(const k in c){const l=[...document.querySelectorAll('[name="'+k+'"]')];const e=l.filter(x=>x.offsetParent)[0]||l[0];if(!e)continue;if(e.type=='checkbox')e.checked=!!c[k];else e.value=c[k];e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}})()""" % json.dumps(campos))


def p(*x):
    print(*x, flush=True)
