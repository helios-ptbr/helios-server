# Imagens do manual

Scripts que refazem as imagens dos manuais com a eleição de exemplo ("Eleição do Clube de Leitura", nome curto
`clube-leitura`, endereço `votacao.exemplo.br`). Não fazem parte do Helios nem dos testes.

Saem **três conjuntos** da mesma rodada de capturas:

| Conjunto | Onde fica | O que é |
|---|---|---|
| manuais | `docs/images/manual/pt-BR/` e `docs/pt-BR/<papel>/imagens/` | 1013 px de largura, marcas numeradas |
| PDF | `tools/imagens_manual/saida/pdf/<papel>/` (ou a pasta de `--pdf-saida` / da variável `PDF_SAIDA`), com `lista.md` | o dobro da largura (2x), com marcas |
| capa | `docs/images/capa/` e `docs/images/capa.png` | sem marcas, com margem larga |

## Nada sai do computador

O Chrome usa o nome `votacao.exemplo.br`, que **não** vale na internet. O `proxy_exemplo.py` aceita só `*.exemplo.br`
(em qualquer porta) e leva tudo para `127.0.0.1:8443`, a instância de teste. O resto ele recusa. O `h.py` abre cada aba
num contexto isolado do Chrome, com esse proxy, e, **antes de qualquer login**, faz um teste que aborta tudo se falhar:
`https://votacao.exemplo.br/` tem de chegar à instância, e `https://exemplo.br/` e `https://example.com/` têm de ser
recusados. Sem o proxy no ar, nada é capturado.

## Como refazer tudo

1. **Instância.** Num worktree limpo do repositório:
   ```
   ./docker/gerar-env.sh imgs votacao.exemplo.br 8443 8080
   ```
   Edite o `.env` (com o nano): `URL_HOST=https://votacao.exemplo.br` (sem porta), `DEBUG=1`, `EMAIL_HOST=mailpit`,
   `EMAIL_PORT=1025`, `AUTH_ENABLED_SYSTEMS=password` e `WELCOME_MESSAGE=Bem-vindo ao Helios, eleições online seguras.`
   O remetente e o e-mail de ajuda já vêm `@exemplo.br`. Não ponha chave de envio de e-mail (nenhum Mailgun, SES ou AWS).
   Suba com banco vazio (`docker compose --profile dev down -v` antes):
   ```
   docker compose --profile dev up -d --build
   ```
2. **Contas de quem administra** (senha `alice-senha-1`, de teste):
   ```
   for u in "francisca@exemplo.br|Francisca" "francisca-inicio@exemplo.br|Francisca" "luiz@exemplo.br|Luiz"; do
     docker compose exec -T -e HELIOS_SENHA='alice-senha-1' web python manage.py criar_administrador "${u%%|*}" --nome "${u##*|}"
   done
   ```
3. **Chrome de testes** na porta 9222, por exemplo
   `chromium --headless=new --remote-debugging-port=9222 --remote-allow-origins='*' --user-data-dir=$HOME/chrome-teste --ignore-certificate-errors --hide-scrollbars about:blank`.
   Os scripts abrem só abas novas, em contexto isolado. Precisam de `websocket-client` e `pillow`. Sem instalar nada no sistema, rode cada script com o `uv`:
   `uv run --no-project --with websocket-client --with pillow python tools/imagens_manual/passo1.py`
   (testado assim; precisa de acesso ao PyPI. Sem rede de pacotes, instale os dois num ambiente virtual seu.)
4. **Proxy**, em outro terminal: `python3 tools/imagens_manual/proxy_exemplo.py` (escuta em `127.0.0.1:3128`).
5. **Passos**, da pasta onde ficam os arquivos de trabalho (`manual.json`, `trustees.json`, `links_apuradores.json`,
   `senhas.json`, `chaves_secretas.json`, `trail.json`: não os versione), com `PYTHONPATH` na pasta dos scripts.
   As capturas brutas e o `caixas.json` vão para `OUT_DIR` (padrão: `tools/imagens_manual/saida/brutas`, fora do git).
   O `passo7.py` (teste de CSV grande, `python3 passo7.py N`) usa `INSTANCIA_DIR`, a pasta do `docker compose` da instância (padrão: a raiz do repositório):
   1. `passo1.py`: página inicial, nova eleição, questões, eleitores, apuradores e administradores.
   2. `passo2.py`: cada apurador gera a chave e envia a chave pública (chaves secretas em `chaves_secretas.json`).
   3. `passo3.py`: congela, envia o e-mail, anula e audita uma cédula e vota na cabine com os quatro eleitores.
   4. `passo4.py`: apuração, decifragem, resultado (com aviso por e-mail) e páginas públicas.
   5. `passo6.py`: cédulas auditadas e verificador de cédula única.
   6. `passo5.py`: cartões dos e-mails (montados da API do Mailpit) e o verificador da eleição inteira.
   (`passo7.py` é o teste de CSV grande, não entra nas imagens.)
   Os textos que os scripts clicam são os da interface em pt-BR. Se um mudar, o script para com erro.
6. **Recorte e marcas**, da raiz do repositório:
   ```
   python3 tools/imagens_manual/anotar.py PASTA_DAS_BRUTAS --legendas [--pdf-saida PASTA]
   ```
   Gera os três conjuntos (`--conjunto manuais|pdf|capa` escolhe um; `--so freeze.png` refaz uma captura).
   `--legendas` escreve sob cada imagem dos manuais a linha "Na imagem: (1) ... (2) ...", a partir de `LEGENDAS`.
7. **Capa**: `python3 tools/imagens_manual/capa.py` monta `docs/images/capa.png` com as capturas de `docs/images/capa/`.
8. Pare o proxy e apague a instância: `docker compose --profile dev down -v`.

## Como as marcas são achadas

Não há coordenadas fixas. Cada captura tem, em `marcas.py`, a lista dos elementos que a legenda cita. O `h.foto` mede
cada um na própria página (em pixels CSS) e grava `caixas.json` ao lado da captura. O `anotar.py` multiplica pelo fator
(2) e desenha as marcas **depois** de reduzir a imagem, para não borrar. A legenda de `LEGENDAS` tem de ter o mesmo número
de itens que a lista de `marcas.py`: o `anotar.py` para se não bater.

Tipos de item em `marcas.py`: `ctl` (botão, link ou campo que **começa** com o texto), `btn` (que **contém** o texto),
`sel` (seletor CSS), `txt` (trecho de texto), `blk` (bloco que contém o texto) e `uni` (união de vários). O quarto valor
escolhe a ocorrência (`-1` é a última).

## E-mails

Em vez da tela do Mailpit, o `passo5.py` monta um cartão em português (De, Para, Cc e Responder para, quando houver,
Assunto e texto) com a API do Mailpit (`127.0.0.1:8025`, que não aparece nas imagens) e o fotografa no Chrome.
Os e-mails cobertos estão na lista `EMAILS` do `passo5.py`.

## Datas e nomes

A eleição não leva ano no nome. Mantenha assim, e use `exemplo.br` nos endereços de exemplo.
