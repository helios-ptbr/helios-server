# Gestor 5: Apuração e liberação do resultado

Este manual cobre o fim da eleição: calcular a apuração, esperar os apuradores e liberar o resultado.

## Como a apuração funciona

1. O Helios **soma as cédulas cifradas**, sem decifrar nenhuma. O resultado é a **apuração cifrada**.
2. **Cada apurador** decifra a sua parte. O Helios decifra a dele sozinho, se for apurador.
3. Você **combina as decifragens**. O Helios mostra o resultado só para você.
4. Você **libera o resultado**. Todos o veem.

**Não há quórum.** O resultado só abre quando **todos** os apuradores decifram. Se um apurador perdeu a chave, o resultado não abre. Veja o [manual do apurador](../apurador/02-guardar-a-chave.md).

## 1. Calcular a apuração cifrada

1. Na página da eleição, em **Próximo passo**, clique em **calcular a apuração cifrada**.
2. Clique em **calcular a apuração cifrada!**.

Isso **encerra a votação**: ninguém mais deposita cédula, e a lista de eleitores não muda mais.

![Calculando a apuração](imagens/compute-tally.png)

*Na imagem: (1) **calcular a apuração cifrada!** (2) **desistir**.*

O cálculo roda em segundo plano. Em eleições grandes, espere. Nos nossos testes, 50.000 eleitores levaram cerca de 80 s.

Quando o cálculo termina, o Helios avisa você por e-mail:

![E-mail de apuração cifrada calculada](imagens/email-apuracao-calculada.png)

## 2. Esperar os apuradores

Se o Helios é o único apurador, ele decifra sozinho, e você pode pular para o passo 3.

Quando o Helios decifra a parte dele, você recebe este aviso:

![E-mail de decifragem do Helios](imagens/email-decifragem-helios.png)

Se há outros apuradores:
1. Avise-os de que a apuração cifrada está pronta. Eles já têm o e-mail com o link.
2. Cada um abre o link, clica em **decifrar com a sua chave**, digita a chave secreta e envia a decifragem parcial. Veja o [manual do apurador 3](../apurador/03-decifrar.md).
3. A página **apuradores** da eleição mostra quem já enviou e quem ainda **aguarda**.

Acompanhe e cobre quem falta. A eleição fica parada até todos enviarem.

Cada decifragem parcial enviada gera um aviso por e-mail para você:

![E-mail de decifragem parcial de um apurador](imagens/email-decifragem-parcial.png)

## 3. Combinar as decifragens

Quando todos os apuradores tiverem decifrado, o link **combinar as decifragens** aparece em **Próximo passo**.

1. Clique em **calcular os resultados**.
2. Clique em **calcular a apuração!**.

O resultado aparece **só para você**.

![O resultado, antes de liberar](imagens/results-admin.png)

*Na imagem: (1) **Próximo passo**: liberar o resultado. (2) Apuração, visível só para quem administra.*

**Se o Helios recusar** ("as decifragens parciais dos apuradores não decifram a apuração"), algum apurador enviou a decifragem de outra apuração, ou a de outra eleição. Peça ao apurador que decifre de novo, com a apuração atual.

## 4. Liberar o resultado

1. Confira o resultado.
2. Clique em **liberar o resultado**.
3. Deixe marcada a caixa para **enviar e-mail aos eleitores**, se quiser avisá-los.
4. Clique em **liberar o resultado!**.

![Liberando o resultado](imagens/release.png)

*Na imagem: (1) Aviso por e-mail aos eleitores. (2) **liberar o resultado!***

Agora todos veem o resultado na página da eleição.

![O resultado publicado](imagens/results-public.png)

*Na imagem: (1) Aviso de eleição concluída. (2) Apuração. (3) **Informações de auditoria**.*

## 5. Depois de liberar

- **Fiscais** podem [verificar a eleição inteira](../fiscal/01-verificar-eleicao.md).
- **Guarde** a impressão digital da eleição e o endereço do resultado.
- O resultado mostra a contagem de **cada opção**. Ele **não mostra** quantos votaram em branco. Veja o [manual 2](02-questoes.md).

## Dúvidas comuns

**Um apurador não responde.** Reenvie o link dele (botão **enviar o acesso**, na página **apuradores**) e cobre. Se ele perdeu a chave, não há recuperação.

**Posso mudar o resultado?** Não. Ele é a soma das cédulas, e qualquer pessoa pode conferi-la.

**O resultado deu errado.** O Helios confere as provas das decifragens. Um resultado que passa por elas é o resultado das cédulas.

Voltar ao [índice do gestor](README.md).
