"""Exemplo do tutorial (parte 3): congelar, e-mail, votos na cabine."""
from h import *

SHORT = 'clube-leitura'
TITULO = 'Eleição do Clube de Leitura'
u = json.load(open('manual.json'))['u']
VOTOS = [('joao', ['Machado de Assis', 'Clarice Lispector'], ['Sim']), ('jose', ['Machado de Assis', 'Cora Coralina'], ['Sim']),
         ('ana', ['Machado de Assis'], ['Não']), ('maria', ['Cora Coralina', 'Graciliano Ramos'], ['Sim'])]

a = alice('francisca@exemplo.br')
a.ir(f'{B}/helios/elections/{u}/freeze', 1)
foto(a, 'freeze')
a.clique('Congelar')
a.esperar_carregar()
time.sleep(3)
a.ir(f'{B}/helios/elections/{u}/view', 1)
p('após congelar:', a.vis(100, 360))
foto(a, 'election-open')
a.ir(f'{B}/helios/elections/{u}/voters/email', 1)
preencher(a, {'subject': TITULO, 'body': 'A votação está aberta até sexta-feira, às 17h.'})
a.js("document.querySelectorAll('pre').forEach(x=>{x.style.whiteSpace='pre-wrap';x.style.wordBreak='break-all'})")  # a prévia não corta a linha longa
foto(a, 'email-voters', cheia=True)
a.clique('Enviar')
a.esperar_carregar()
time.sleep(7)
s = senhas(SHORT)
p('senhas:', list(s))
json.dump(s, open('senhas.json', 'w'))
a.fechar()


def marcar(a, rotulos):
    return a.js("""(()=>{const want=%s;let n=0;for(const l of document.querySelectorAll('label')){const t=l.textContent.trim();if(want.includes(t)){(l.control||document.getElementById(l.htmlFor)||l.querySelector('input')).click();n++}}return n})()""" % json.dumps(rotulos))


# auditoria: uma cédula é anulada e auditada, e a cédula auditada é publicada (fica em trail.json para o passo6)
b = Aba()
b.ir(f'{B}/helios/e/{SHORT}/vote', 4)
b.clique('Iniciar')
time.sleep(2)
marcar(b, ['Graciliano Ramos'])
b.clique('Próximo')
time.sleep(2)
marcar(b, ['Sim'])
b.clique('Prosseguir') or b.clique('Próximo')
time.sleep(2)
p('auditoria: revisão?', 'Revise' in b.texto())
b.clique('Anular e auditar')
time.sleep(1)
foto(b, 'cabine-anular', 1100, 800, cheia=True)
b.js("[...document.querySelectorAll('a,button,input')].filter(x=>x.offsetParent&&(x.value||x.textContent).trim().startsWith('Anular e auditar')).pop().click()")
time.sleep(4)
p('auditoria:', b.vis(0, 200))
foto(b, 'cedula-auditada', 1100, 800, cheia=True)
trail = b.js("document.querySelector('#audit_trail').value")
json.dump({'trail': trail}, open('trail.json', 'w'))
b.clique('publicar cédula auditada')
time.sleep(3)
p('diálogos', b.dialogos)
b.fechar()

for i, (login, q1, q2) in enumerate(VOTOS):
    b = Aba()
    primeiro = (i == 0)
    b.ir(f'{B}/helios/e/{SHORT}/vote', 4)
    if primeiro:
        foto(b, 'booth-start', 1100, 800)
    b.clique('Iniciar')
    time.sleep(2)
    p(login, 'q1', marcar(b, q1))
    if primeiro:
        foto(b, 'booth-question', 1100, 800)
    b.clique('Próximo')
    time.sleep(2)
    p(login, 'q2', marcar(b, q2))
    b.clique('Prosseguir') or b.clique('Próximo')
    time.sleep(2)
    p(login, 'revisão?', 'Revise' in b.texto())
    if primeiro:
        foto(b, 'booth-review', 1100, 800)
    b.clique('Prosseguir para o login')
    time.sleep(8)
    b.js(f"document.querySelector('#id_voter_id').value={json.dumps(login)};document.querySelector('#id_password').value={json.dumps(s[login])}")
    if primeiro:
        foto(b, 'cast-login')
    b.js("document.querySelector('input[type=submit],button[type=submit]').click()")
    b.esperar_carregar()
    time.sleep(3)
    p(login, b.url().split('/')[-1])
    if primeiro:
        foto(b, 'cast-done')
    b.fechar()
