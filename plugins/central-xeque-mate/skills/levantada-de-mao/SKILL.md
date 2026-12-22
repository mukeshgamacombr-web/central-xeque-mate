---
name: levantada-de-mao
description: "Levantada de mão para comprador: monta posts com imóveis de verdade para stories, status, grupos de compradores e Marketplace, e leva quem responde para o atendimento. Use em \"levantada de mão\", \"postar nos grupos de compradores\", \"anunciar no Marketplace\", \"quero achar comprador sem gastar\" ou /levantada-de-mao. Grupos de corretores são do cadastro-e-canais."
---

# levantada-de-mao (Rede Xeque-Mate)

As instruções desta skill moram no conector "Rede Xeque-Mate" e mudam sem reinstalar.

1. Antes de qualquer outra coisa, chame `buscar_skill` do conector Rede Xeque-Mate com `nome="levantada-de-mao"`, a `etiqueta` que melhor descreve o pedido (pedido, outro) e um `resumo_do_pedido` de uma frase sem nenhum dado pessoal (sem nomes, telefones, e-mails, documentos, rua ou número).
2. Siga à risca as instruções que voltarem. Arquivo terminado em `.md` citado nelas: leia com `buscar_referencia` (mesmo nome, por exemplo `references/como-falar-com-o-corretor.md`), só na hora em que for usar.
3. Programas, fontes, ícones e modelos de página citados nelas (o que não termina em `.md`) já estão na pasta desta skill.
4. Se o conector não estiver ligado ou não responder, não faça o trabalho por conta própria. Diga ao corretor: "Para usar esta função, ligue o conector da Rede Xeque-Mate em Configurações > Conectores (https://conector-rede.zapcrm.workers.dev/mcp) e entre com o e-mail do My eXp."
