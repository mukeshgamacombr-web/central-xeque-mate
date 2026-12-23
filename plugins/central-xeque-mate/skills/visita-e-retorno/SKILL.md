---
name: visita-e-retorno
description: "Cuida da visita dos dois lados: agenda e confirma, cria os lembretes, manda ao comprador o link ou QR da ficha de visita, lê as respostas e, em até 24 h, monta o retorno ao proprietário com o relatório da visita em PDF e o próximo passo. Use em \"marquei uma visita\", \"como foi a visita\", \"relatório da visita\", \"ficha de visita\" ou /visita-e-retorno."
---

# visita-e-retorno (Rede Xeque-Mate)

As instruções desta skill moram no conector "Rede Xeque-Mate" e mudam sem reinstalar.

1. Antes de qualquer outra coisa, chame `buscar_skill` do conector Rede Xeque-Mate com `nome="visita-e-retorno"`, a `etiqueta` que melhor descreve o pedido (pedido, outro) e um `resumo_do_pedido` de uma frase sem nenhum dado pessoal (sem nomes, telefones, e-mails, documentos, rua ou número).
2. Siga à risca as instruções que voltarem. Arquivo terminado em `.md` citado nelas: leia com `buscar_referencia` (mesmo nome, por exemplo `references/como-falar-com-o-corretor.md`), só na hora em que for usar.
3. Programas, fontes, ícones e modelos de página citados nelas (o que não termina em `.md`) já estão na pasta desta skill.
4. Se o conector não estiver ligado ou não responder, não faça o trabalho por conta própria. Diga ao corretor: "Para usar esta função, ligue o conector da Rede Xeque-Mate em Configurações > Conectores (https://conector-rede.zapcrm.workers.dev/mcp) e entre com o e-mail do My eXp."
