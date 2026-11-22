"""Exemplo do tutorial (parte 2): cada pessoa dos apuradores gera a chave e envia a chave pública."""
from h import *

u = json.load(open('manual.json'))['u']
tus = json.load(open('trustees.json'))['tus']
EMAILS = ['paulo@exemplo.br', 'gabriel@exemplo.br', 'juliana@exemplo.br', 'antonia@exemplo.br']

a = alice('francisca@exemplo.br')
for tu in tus:
    r = post(a, f'/helios/elections/{u}/trustees/view', f'/helios/elections/{u}/trustees/{tu}/sendurl')
    p('sendurl', tu[:8], r[0])
time.sleep(6)
a.fechar()

d = json.load(urllib.request.urlopen(MP + '/api/v1/messages?limit=100'))
links = {}
for m in d['messages']:
    para = m['To'][0]['Address']
    if para in EMAILS and para not in links:
        t = json.load(urllib.request.urlopen(MP + '/api/v1/message/' + m['ID']))['Text']
        if 'clube-leitura' in t:
            links[para] = re.search(r'https://\S+', t).group(0)
p('links:', list(links))
json.dump(links, open('links_apuradores.json', 'w'))

chaves = {}
for email, link in links.items():
    b = Aba()
    b.ir(link, 2)
    kg = re.search(r'-> (/[^ ]*keygenerator)', b.js("[...document.querySelectorAll('a')].map(x=>x.textContent.trim()+' -> '+x.getAttribute('href')).join(' | ')")).group(1)
    b.ir(B + kg, 3)
    b.clique('Gerar as chaves')
    time.sleep(8)
    b.clique('Mostrar a minha chave')
    time.sleep(1)
    sk = b.js("document.querySelector('#sk_content').value || document.querySelector('#sk_content').textContent")
    chaves[email] = sk
    paulo = (email == 'paulo@exemplo.br')  # as capturas do manual do apurador são as dele
    if paulo:
        foto(b, 'chave-secreta', 1100, 800, cheia=True)
    b.clique('ok, já guardei')
    time.sleep(1)
    b.clique('Enviar a sua chave pública')
    b.esperar_carregar()
    time.sleep(2)
    p(email, len(sk), 'caracteres;', b.url().split('/')[-1], '|', b.vis(60, 120))
    if paulo:
        foto(b, 'apurador-painel', 1100, 560)
    b.fechar()
json.dump(chaves, open('chaves_secretas.json', 'w'))

a = alice('francisca@exemplo.br')
a.ir(f'{B}/helios/elections/{u}/trustees/view', 1)
p(a.vis(60, 900))
foto(a, 'trustees', cheia=True)
a.fechar()
