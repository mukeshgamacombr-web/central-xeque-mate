# A pasta do cérebro no Drive

```
Central Xeque-Mate/
├── Registro do Cérebro   ← PLANILHA Google
├── Atualizar o Projeto   ← DOC Google
├── imoveis/
├── entregas/
└── _bruto/
```

## Antes de criar
Pasta com "TESTE" no nome não vale: ignore, crie ou use a outra e avise em uma linha na hora ("Ignorei a pasta de teste [nome].").
Busque uma pasta chamada "Central Xeque-Mate" que não esteja na lixeira. Procure também o nome antigo "Cérebro do Corretor" (corretor que instalou antes de 20/12): achou, use essa, sem renomear nem criar outra.
- Achou uma: use essa. Confira o que tem dentro e crie só o que faltar.
- Achou mais de uma: não crie outra. Use a mais antiga e diga ao corretor em uma linha: "Achei 2 pastas com o nome Central Xeque-Mate. Vou usar a de [data]. A outra pode ir para a lixeira quando você quiser." Não apague nada.
- Não achou: crie.

## Como criar
1. Pasta "Central Xeque-Mate" na raiz do Meu Drive.
2. Dentro dela, as pastas `imoveis`, `entregas` e `_bruto`. A `imoveis` fica vazia: cada imóvel ganha a sua pasta lá dentro pela skill pasta-do-imovel. A pasta do mês (`entregas/AAAA-MM`) é criada pela primeira skill que entregar algo, não aqui.
3. Planilha "Registro do Cérebro": suba um CSV só com o cabeçalho, pedindo para o Drive converter em planilha Google. Se não converter, crie uma planilha Google vazia e escreva o cabeçalho pelo conector de Planilhas.
   Cabeçalho: `data,skill,o quê,link`
4. Doc "Atualizar o Projeto": suba em Markdown pedindo para o Drive converter em Doc Google (funcionou no teste de 14/12). Conteúdo:

```
# Atualizar o Projeto

Quando uma conversa mostrar algo novo da sua identidade (comissão nova, bairro novo, modelo novo), eu anoto aqui. Você sobe a mudança no conhecimento do Projeto e marca como feito.

| data | o que mudou | qual arquivo do Projeto | feito |
|---|---|---|---|
```

5. Primeira linha na planilha, pelo conector de Planilhas, com "adicionar linha":
   `AAAA-MM-DD,comecar,instalação conferida (N de 6 obrigatórios ligados),<link da pasta>`
   Esta linha também é o teste de que a planilha aceita gravação. Se falhar, a pasta fica e o item "Planilhas do Google" entra como ⚠️ na resposta.

## No modo ajuda
Não cria nada novo se a pasta está inteira. Se sumiu algo (alguém apagou a planilha, por exemplo), cria de novo só o que sumiu e diz em "Guardei". Se a pasta inteira sumiu, olhe a lixeira primeiro: se estiver lá, diga ao corretor para restaurar em vez de criar outra, porque as entregas antigas estão dentro dela.

## Lições
- Emoji fora do básico chega quebrado no Doc. Na pasta, use ✅ ⏳ ⚠️ ou escreva por extenso.
- O conector do Drive cria arquivo novo, mas não muda o conteúdo de um que já existe. Linha nova na planilha é pelo conector de Planilhas. Texto novo no Doc é pelo conector de Docs.
