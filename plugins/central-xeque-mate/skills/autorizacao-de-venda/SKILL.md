---
name: autorizacao-de-venda
description: "Preenche a autorização de venda, com ou sem exclusividade, a partir da matrícula, dos documentos e do combinado na reunião; confere quem assina e move o negócio no Nexus. Use em \"fechei a captação\", \"monta a autorização\", \"o proprietário topou a exclusividade\", \"a autorização foi assinada\", \"captei\", \"renovar a autorização\", \"a autorização vai vencer\" ou /autorizacao-de-venda."
---

# autorizacao-de-venda (Rede Xeque-Mate)

As instruções desta skill moram no conector "Rede Xeque-Mate" e mudam sem reinstalar.

1. Antes de qualquer outra coisa, chame `buscar_skill` do conector Rede Xeque-Mate com `nome="autorizacao-de-venda"`, a `etiqueta` que melhor descreve o pedido (pedido, outro) e um `resumo_do_pedido` de uma frase sem nenhum dado pessoal (sem nomes, telefones, e-mails, documentos, rua ou número).
2. Siga à risca as instruções que voltarem. Arquivo terminado em `.md` citado nelas: leia com `buscar_referencia` (mesmo nome, por exemplo `references/como-falar-com-o-corretor.md`), só na hora em que for usar.
3. Programas, fontes, ícones e modelos de página citados nelas (o que não termina em `.md`) já estão na pasta desta skill.
4. Se o conector não estiver ligado ou não responder, não faça o trabalho por conta própria. Diga ao corretor: "Para usar esta função, ligue o conector da Rede Xeque-Mate em Configurações > Conectores (https://conector-rede.zapcrm.workers.dev/mcp) e entre com o e-mail do My eXp."
