---
name: "personas-sinteticas-brasil"
description: "Personas sintéticas brasileiras, sorteadas com pesos do IBGE e da ABEP, para testar o que você cria (massa de dados ou painel de usuários). Também atende por pessoas sintéticas. Sem contexto do objetivo, pergunta o escopo antes de gerar."
---

# Personas sintéticas do Brasil

O script sorteia as pessoas com pesos reais do Brasil. Você só faz o que exige julgamento. Isso economiza tokens e evita o vício conhecido de LLM: inventar gente parecida entre si, estereotipada e simpática demais.

`S` = `python3 <pasta desta skill>/scripts/gerar.py` (sem instalar nada, sem rede).

## Gate: escopo antes de gerar

Não rode o script sem saber para que servem as pessoas. Antes, confira se a conversa, o material enviado ou o que já se sabe do projeto respondem:

1. **O quê:** o que vai ser testado ou preenchido (app, curso, post, preço, banco...).
2. **Para quê:** a decisão ou o problema que o resultado vai ajudar a resolver.
3. **Para quem:** o público pretendido. "Ainda não sei" vale como resposta.

Se o **o quê** ou o **para quê** estiver faltando, pare e pergunte, de uma vez, só o que falta (com a ferramenta de perguntas, se houver). Não gere nada "para adiantar" nem assuma um objetivo. Se a resposta continuar vaga, devolva o escopo como você entendeu em uma ou duas linhas e espere a confirmação. Sem ninguém para responder, entregue só as perguntas.

Se o contexto já responde, não pergunte: diga o escopo entendido em uma linha e gere. Um nome de projeto sozinho não é escopo, a menos que você saiba o que ele é e o que será testado.

## Escolha o modo

| Pedido | Modo |
|---|---|
| Preencher banco, tela, formulário, dashboard | **Dados** |
| Entender ou definir público | **Painel** |
| Saber se algo funciona, convence ou dá para entender | **Painel + teste** |

Passado o gate, se só o público estiver em aberto, assuma o mais provável e diga qual em uma linha.

## Formato da saída

JSON por padrão, nos dois modos. CSV, SQL ou Markdown só quando o usuário pedir. Entregue como arquivo; sem como enviar arquivo, cole o JSON em um bloco de código. Não reescreva as pessoas em tabela ou lista por fora: é gastar duas vezes a mesma informação.

## Dados

```bash
S dados 200 --saida pessoas.json --extremos \
  --extra "plano=gratis:70,pago:30" --extra "acessos_mes=int:0:60"
```

- `--extra` cria os campos do produto: `campo=a:60,b:40`, `campo=int:MIN:MAX` ou `campo=data:INI:FIM`.
- `--extremos` acrescenta 18 casos que quebram telas (nome enorme, emoji, homônimos, 29/02, 18 anos hoje). Use sempre que o destino for formulário ou app.
- `--vazios 15` deixa 15% dos campos opcionais em branco. Se pedirem: `--formato csv`, ou `--formato sql --tabela x` para INSERT.
- Filtros, também no painel: `--idade 25-45 --sexo F --uf SP,RJ --classe B2,C1 --escolaridade MC,SC`. Classes: AB1, B2, C1, C2, DE. Escolaridade: FI, FC, MC, SC.
- `--semente N` repete o resultado. `S dados -h` lista o resto.

Entregue o arquivo e o resumo que o script imprime. Não abra nem cole as linhas: é o maior gasto evitável aqui.

## Painel

```bash
S painel 6 --idade 25-45 --tema 0-2 --saida personas.json
```

`--tema` é o quanto o público já sabe do assunto: 0 nunca ouviu, 1 ouviu e não usa, 2 básico, 3 usa bem, 4 domina. Defina sempre que o alvo tiver nível, como um curso "do zero" (0-2), senão o painel mistura iniciante com especialista.

O painel já sai na tela, mesmo com `--saida`: não rode `cat` nem abra o arquivo depois, é gastar o dobro.

Seis bastam. Use 8 a 10 só com públicos bem diferentes. O painel já traz céticos e alguém de fora do público, porque é deles que vem a informação nova.

### Campos do produto (QA)

Quando o escopo do app, site ou produto é conhecido, o perfil sozinho não basta: acrescente com `--extra` os dados de que um QA precisa para montar o caso de teste de cada pessoa. Deduza-os das telas, regras e fluxos do produto, sem esperar o usuário listar. De três a seis campos costumam cobrir:

- **Entrada:** o que a pessoa cadastraria no primeiro uso.
- **Caminho:** o que muda o fluxo (tipo de conta, plano, forma de uso, permissão negada).
- **Volume e borda:** quanto histórico ela tem, incluindo nenhum e muito, e o dado incomum que o produto precisa aceitar.

Para uma loja virtual:

```bash
S painel 6 --tema 0-3 --saida personas.json \
  --extra "historico=conta nova sem pedidos:40,poucos pedidos:40,mais de 50 pedidos:20" \
  --extra "pagamento=pix:50,cartao:40,boleto:10" \
  --extra "entrega=casa:70,retirada:20,endereco sem numero:10"
```

Cada campo é sorteado sozinho. Junte em um só o que depende um do outro (como `historico` acima), para não sair conta nova com 80 pedidos, e não use vírgula dentro de um valor. Os pesos são seus, para cobrir os casos, e não medem o mercado. Diga em uma linha quais campos criou.

Cada pessoa vem com um `jeito`, a personalidade, sorteada sem olhar idade, sexo ou classe. É uma tendência que dá o tom das reações, não um roteiro: a pessoa pode surpreender quando o que ela encontra pede outra coisa. Não transforme `jeito` nem `trava` em achado por si só (quem desconfia também se convence) e não os expanda em biografia.

Se pediram só o público, entregue o JSON e, em até duas frases, o padrão que muda a decisão. Conserte apenas combinação impossível, sem trocar por alguém mais conveniente. Se o usuário pedir `--formato md`, sai uma linha por pessoa.

Em nova rodada do mesmo projeto, releia `personas.json` e cite P1, P2... Gere outro painel quando a versão já foi ajustada para aquelas pessoas.

## Teste

1. **Use a coisa de verdade.** Abra o app, leia o roteiro, veja a página. Se só der para ler o código ou uma descrição, diga isso no resultado.
2. **Dê a cada pessoa uma tarefa**, não uma pergunta de opinião. "Faça seu primeiro pedido" revela mais que "você gostou?". Use na tarefa os campos do produto daquela pessoa.

| Alvo | Tarefa | Observe |
|---|---|---|
| App, site | Concluir a ação principal no primeiro uso | Onde para, o que não entende, o que digita errado |
| Curso, aula | Decidir a matrícula e aplicar a 1ª aula | Pré-requisito oculto, promessa vaga, ponto de abandono |
| Vídeo, post | Encontrar no feed, sem contexto | Segundo ou linha em que sai, o que lembra depois |
| Venda, preço | Decidir com o dinheiro e a alternativa que tem | Objeção sem resposta, com o que compara |
| Jogo | Jogar sem explicação | Regra não entendida, motivo para voltar |
| Ideia | Contar como resolve isso hoje | Se o problema existe e se vale trocar |

3. **Aja pela situação e pelo jeito da pessoa** (tema, motivo, trava, uso, jeito). Idade, sexo, região e classe não explicam comportamento sozinhas.
4. **Deixe desistir.** Quem abandona não volta para elogiar. Se todos gostaram, refaça com foco em quem sairia primeiro.
5. **Prenda cada achado a um trecho**: tela, frase, minuto. Sem trecho, é palpite e fica fora.

Faça tudo em uma passada, sem diálogo encenado nem biografia. Entregue assim:

```
**Veredito:** uma frase.

| Onde | Quem | O que acontece | Gravidade | Ajuste |
(até 7 linhas, da pior para a menor; gravidade: impede, atrapalha, detalhe)

**Funcionou:** só o que alguém usou de fato.
**Confirme com gente real:** 1 a 3 perguntas, e a quem fazer.
```

Exemplo de linha: `| Cadastro, campo "apelido de usuário" | P2, P5 | não sabem para que serve e saem | impede | pedir depois do primeiro uso |`

## Limites

- Painel sintético levanta hipótese, não mede mercado. Escreva "4 das 6 pessoas do painel", nunca "67% do público", e não estime conversão ou venda com ele.
- As pessoas não existem. Não as transforme em depoimento, avaliação, número de alunos nem conta falsa: engana quem compra. Se pedirem, ofereça um roteiro para colher depoimentos reais.
- E-mails usam `example.com` e o CPF (`--cpf`) é inválido de propósito. Não dispare SMS nem WhatsApp para os telefones.
- Perguntaram de onde vêm os números? Leia `references/fontes.md`.