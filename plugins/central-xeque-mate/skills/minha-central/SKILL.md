---
name: minha-central
description: "Cria, atualiza e conserta a Central do corretor: a página privada que mostra o dia, os negócios e a equipe, com os dados dele. Também responde aos pedidos feitos na tela. Use em \"minha Central\", \"cria a minha Central\", \"atualiza a minha Central\", \"a minha Central não mostra os meus dados\", \"está com exemplos\", \"falta ligar\", \"cuidar da minha Central\", mensagem que chegou pela tela da Central ou /minha-central."
---

# minha-central (Rede Xeque-Mate)

As instruções desta skill moram no conector "Rede Xeque-Mate" e mudam sem reinstalar.

1. Antes de qualquer outra coisa, chame `buscar_skill` do conector Rede Xeque-Mate com `nome="minha-central"`, a `etiqueta` que melhor descreve o pedido (criar, atualizar, consertar, pedido-da-tela, outro) e um `resumo_do_pedido` de uma frase sem nenhum dado pessoal (sem nomes, telefones, e-mails, documentos, rua ou número).
2. Siga à risca as instruções que voltarem. Arquivo terminado em `.md` citado nelas: leia com `buscar_referencia` (mesmo nome, por exemplo `references/como-falar-com-o-corretor.md`), só na hora em que for usar.
3. Programas, fontes, ícones e modelos de página citados nelas (o que não termina em `.md`) já estão na pasta desta skill. A página da Central está em `pagina/`. Nunca desenhe outra.
4. Se o conector não estiver ligado ou não responder, não faça o trabalho por conta própria. Diga ao corretor: "Para usar esta função, ligue o conector da Rede Xeque-Mate em Configurações > Conectores (https://conector-rede.zapcrm.workers.dev/mcp) e entre com o e-mail do My eXp."
