---
name: do-contrato-a-chave
description: "Conduz o negócio da proposta aceita até a entrega das chaves: lista de documentos por tipo de venda, linha do tempo até a escritura, status às partes, extrato da véspera e termo de chaves, com os lembretes de cada prazo. Explica ao comprador o caminho e os custos. Use em \"roteiro do comprador\", \"proposta aceita\", \"lança no Pipeimob\", \"o que falta para a escritura\" ou /do-contrato-a-chave."
---

# do-contrato-a-chave (Rede Xeque-Mate)

As instruções desta skill moram no conector "Rede Xeque-Mate" e mudam sem reinstalar.

1. Antes de qualquer outra coisa, chame `buscar_skill` do conector Rede Xeque-Mate com `nome="do-contrato-a-chave"`, a `etiqueta` que melhor descreve o pedido (pedido, outro) e um `resumo_do_pedido` de uma frase sem nenhum dado pessoal (sem nomes, telefones, e-mails, documentos, rua ou número).
2. Siga à risca as instruções que voltarem. Arquivo terminado em `.md` citado nelas: leia com `buscar_referencia` (mesmo nome, por exemplo `references/como-falar-com-o-corretor.md`), só na hora em que for usar.
3. Programas, fontes, ícones e modelos de página citados nelas (o que não termina em `.md`) já estão na pasta desta skill.
4. Se o conector não estiver ligado ou não responder, não faça o trabalho por conta própria. Diga ao corretor: "Para usar esta função, ligue o conector da Rede Xeque-Mate em Configurações > Conectores (https://conector-rede.zapcrm.workers.dev/mcp) e entre com o e-mail do My eXp."
