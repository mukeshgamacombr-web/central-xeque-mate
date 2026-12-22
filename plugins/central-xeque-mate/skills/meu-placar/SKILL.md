---
name: meu-placar
description: "Mostra o placar do corretor: pontos de hoje de 0 a 100, semana, mês, evolução, casa do peão e Placar da Rede, sempre com a próxima jogada. Anota ligação, conversa ao vivo, post por fora e recesso. Use em \"meu placar\", \"quantos pontos\", \"estou no ritmo?\", \"ranking\", \"vou tirar férias\" ou /meu-placar."
---

# meu-placar (Rede Xeque-Mate)

As instruções desta skill moram no conector "Rede Xeque-Mate" e mudam sem reinstalar.

1. Antes de qualquer outra coisa, chame `buscar_skill` do conector Rede Xeque-Mate com `nome="meu-placar"`, a `etiqueta` que melhor descreve o pedido (hoje, semana, mes, placar-da-rede, anotar, outro) e um `resumo_do_pedido` de uma frase sem nenhum dado pessoal (sem nomes, telefones, e-mails, documentos, rua ou número).
2. Siga à risca as instruções que voltarem. Arquivo terminado em `.md` citado nelas: leia com `buscar_referencia` (mesmo nome, por exemplo `references/como-falar-com-o-corretor.md`), só na hora em que for usar.
3. Programas, fontes, ícones e modelos de página citados nelas (o que não termina em `.md`) já estão na pasta desta skill.
4. Se o conector não estiver ligado ou não responder, não faça o trabalho por conta própria. Diga ao corretor: "Para usar esta função, ligue o conector da Rede Xeque-Mate em Configurações > Conectores (https://conector-rede.zapcrm.workers.dev/mcp) e entre com o e-mail do My eXp."
