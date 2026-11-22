#!/usr/bin/env python3
"""Proxy local das capturas: nada sai do computador.

Aceita CONNECT só para *.exemplo.br (em qualquer porta) e liga sempre em 127.0.0.1:8443, a instância de teste.
Recusa todo o resto (HTTP puro, exemplo.br sem subdomínio, example.com, qualquer outro nome).
O Chrome usa este proxy num contexto isolado (h.py, `proxyServer`), então ele nunca resolve DNS de fora.

Uso:  python3 proxy_exemplo.py            (escuta em 127.0.0.1:3128; Ctrl+C para parar)
"""
import asyncio
import os
import sys

ESCUTA = ('127.0.0.1', int(os.environ.get('PROXY_PORTA', '3128')))
DESTINO = ('127.0.0.1', 8443)


def permitido(host):
    h = host.lower().rstrip('.')
    return h.endswith('.exemplo.br') and len(h) > len('.exemplo.br')


async def canal(r, w):
    try:
        while True:
            d = await r.read(65536)
            if not d:
                break
            w.write(d)
            await w.drain()
    except (ConnectionError, asyncio.CancelledError):
        pass
    finally:
        try:
            w.close()
        except Exception:
            pass


async def cliente(r, w):
    try:
        linha = (await asyncio.wait_for(r.readline(), 10)).decode('latin-1').split()
        while (await r.readline()) not in (b'\r\n', b'\n', b''):  # descarta os cabeçalhos
            pass
        if len(linha) < 2 or linha[0] != 'CONNECT':
            w.write(b'HTTP/1.1 405 Method Not Allowed\r\nConnection: close\r\n\r\n')
        elif not permitido(linha[1].rsplit(':', 1)[0]):
            print('RECUSADO', linha[1], flush=True)
            w.write(b'HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n')
        else:
            ur, uw = await asyncio.open_connection(*DESTINO)
            print('ok', linha[1], '->', '%s:%d' % DESTINO, flush=True)
            w.write(b'HTTP/1.1 200 Connection established\r\n\r\n')
            await w.drain()
            await asyncio.gather(canal(r, uw), canal(ur, w))
            return
        await w.drain()
    except Exception as e:
        print('erro', e, file=sys.stderr, flush=True)
    finally:
        w.close()


async def main():
    s = await asyncio.start_server(cliente, *ESCUTA)
    print('proxy em %s:%d, só *.exemplo.br -> %s:%d' % (ESCUTA + DESTINO), flush=True)
    async with s:
        await s.serve_forever()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
