"""Exemplo do tutorial (parte 6): páginas das cédulas auditadas e verificador de cédula única. Rode depois do passo4."""
from h import *

u = json.load(open('manual.json'))['u']
trail = json.load(open('trail.json'))['trail']

c = Aba()
c.ir(f'{B}/helios/elections/{u}/audited-ballots/', 1)
p(c.vis(60, 300))
foto(c, 'cedulas-auditadas', 1100, 640)
c.ir(f'{B}/booth/single-ballot-verify.pt-BR.html?election_url=/helios/elections/{u}', 3)
c.js("document.querySelector('textarea[name=audit_trail]').value=%s" % json.dumps(trail))
c.clique('Verificar')
time.sleep(6)
t = re.sub(r'\s+', ' ', c.texto())
p(t[-260:])
foto(c, 'verificador-cedula', 1100, 900, cheia=True)
c.fechar()
