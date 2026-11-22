"""Capturas extras para os manuais por papel: cartões dos e-mails (montados da API do Mailpit) e o verificador.
Rode depois do passo4."""
import html
from h import *

SHORT = 'clube-leitura'
TITULO = 'Eleição do Clube de Leitura'
u = json.load(open('manual.json'))['u']
d = json.load(urllib.request.urlopen(MP + '/api/v1/messages?limit=200'))

# nome da imagem -> (destinatário, assunto, assunto exato?)
EMAILS = [
    ('email-eleitor', 'joao@exemplo.br', TITULO, True, -1),   # o mais antigo                     # convite, ID do eleitor e senha
    ('email-voto-registrado', 'joao@exemplo.br', TITULO + ' - voto depositado', True),
    ('email-resultado-liberado', 'joao@exemplo.br', 'Apuração liberada', False),
    ('email-apurador', 'paulo@exemplo.br', 'a sua página de apurador', False),
    ('email-chave-publica', 'francisca@exemplo.br', TITULO + ' - envio da chave pública', False),
    ('email-eleitores-processados', 'francisca@exemplo.br', 'arquivo de eleitores processado', True),
    ('email-apuracao-calculada', 'francisca@exemplo.br', 'apuração cifrada calculada', True),
    ('email-decifragem-helios', 'francisca@exemplo.br', 'Decifragem do Helios', True),
    ('email-decifragem-parcial', 'francisca@exemplo.br', TITULO + ' - decifragem parcial', False),
]

CSS = """body{margin:0;padding:24px;background:#fff;font-family:'DejaVu Sans',Arial,sans-serif;color:#24292f}
.c{border:2px solid #d0d7de;border-radius:10px;width:960px;overflow:hidden}
.cab{background:#f6f8fa;padding:14px 20px;border-bottom:2px solid #d0d7de;font-size:17px;line-height:1.7}
.cab b{display:inline-block;width:150px;color:#57606a}
.assunto{font-size:21px;font-weight:bold;margin-top:6px}
.texto{padding:20px;font-size:17px;line-height:1.5;white-space:pre-wrap;word-wrap:break-word}
.l{min-height:1.5em}"""


def pessoas(lista):
    return ', '.join(('%s &lt;%s&gt;' % (html.escape(x['Name']), x['Address'])) if x.get('Name') else x['Address']
                     for x in lista or [])


def cartao(nome, para, assunto, exato, qual=0):
    achados = [m for m in d['messages'] if m['To'][0]['Address'] == para and
               (m['Subject'] == assunto if exato else m['Subject'].startswith(assunto))]
    m = achados[qual] if achados else None
    if not m:
        p('SEM E-MAIL:', nome, para, assunto)
        return
    t = json.load(urllib.request.urlopen(MP + '/api/v1/message/' + m['ID']))
    linhas = [('De', pessoas([t['From']]), 'de'), ('Para', pessoas(t['To']), 'para')]
    if t.get('Cc'):
        linhas.append(('Cc', pessoas(t['Cc']), 'cc'))
    if t.get('ReplyTo'):
        linhas.append(('Responder para', pessoas(t['ReplyTo']), 'resp'))
    cab = ''.join('<div class="%s"><b>%s</b>%s</div>' % (c, k, v) for k, v, c in linhas)
    doc = '<style>%s</style><div class="c"><div class="cab">%s<div class="assunto">%s</div></div><div class="texto">%s</div></div>' % (
        CSS, cab, html.escape(t['Subject']),
        ''.join('<div class="l">%s</div>' % (html.escape(l) or '&nbsp;') for l in t['Text'].strip().split('\n')))
    a = Aba()
    a.ir('about:blank', 0.3)
    a.js('document.open();document.write(%s);document.close()' % json.dumps(doc))
    time.sleep(0.5)
    foto(a, nome, 1010, 400, cheia=True)
    a.fechar()


for e in EMAILS:
    cartao(*e)

# verificador da eleição inteira
v = Aba()
v.ir(f'{B}/helios/e/{SHORT}', 2)
href = v.js("[...document.querySelectorAll('a')].map(x=>x.getAttribute('href')).find(h=>h&&h.indexOf('/verifier/')==0)")
p('verifier href', href)
v.ir(B + href, 2)
foto(v, 'verificador-eleicao-inicio', 1100, 560)
v.clique('iniciar a verificação')
time.sleep(25)
p(v.vis(0, 300))
# a página é longa: tira o miolo das seções Cédulas e Apuração, que só repetem linhas "VERIFICADO"
v.js("(()=>{const h=[...document.querySelectorAll('h3')];const corta=(a,b)=>{let n=a.nextSibling;while(n&&n!==b){const x=n.nextSibling;n.remove();n=x}};corta(h[3],h[4]);corta(h[1],h[2])})()")
foto(v, 'verificador-eleicao', 1100, 800, cheia=True)
v.fechar()
