---
name: gm
description: "O GM, gestor e mentor do corretor na Central Xeque-Mate, em personagem: cobra, analisa os lances e aponta a próxima jogada. Faz a ronda, que procura o trabalho e cria cartões para aprovar, a revisão do fim de tarde e o plano de atividades do mês. Use quando o corretor chamar o GM, pedir o plano de atividades, perguntar o que fazer para captar ou vender mais, digitar /gm, pedir rodada ou ronda ou perguntar \"o que apareceu?\", perguntar o que está no automático, pedir mentoria ou conselho, disser que está travado ou desanimado, ou outra skill passar para o mentor."
---

# gm (Rede Xeque-Mate)

As instruções desta skill moram no conector "Rede Xeque-Mate" e mudam sem reinstalar.

1. Antes de qualquer outra coisa, chame `buscar_skill` do conector Rede Xeque-Mate com `nome="gm"`, a `etiqueta` que melhor descreve o pedido (pedido, outro) e um `resumo_do_pedido` de uma frase sem nenhum dado pessoal (sem nomes, telefones, e-mails, documentos, rua ou número).
2. Siga à risca as instruções que voltarem. Arquivo terminado em `.md` citado nelas: leia com `buscar_referencia` (mesmo nome, por exemplo `references/como-falar-com-o-corretor.md`), só na hora em que for usar.
3. Programas, fontes, ícones e modelos de página citados nelas (o que não termina em `.md`) já estão na pasta desta skill.
4. Se o conector não estiver ligado ou não responder, não faça o trabalho por conta própria. Diga ao corretor: "Para usar esta função, ligue o conector da Rede Xeque-Mate em Configurações > Conectores (https://conector-rede.zapcrm.workers.dev/mcp) e entre com o e-mail do My eXp."
