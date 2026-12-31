# Personas sintéticas do Brasil

Sorteia pessoas brasileiras com pesos do IBGE e da ABEP para preencher bancos e telas ou testar apps, cursos, posts e preços. Só Python 3 (biblioteca padrão), sem rede.

## Uso direto do script

A partir desta pasta:

```bash
python3 scripts/gerar.py painel 6 --idade 25-45 --saida personas.json
python3 scripts/gerar.py dados 200 --saida pessoas.json --extremos
python3 scripts/gerar.py dados -h
```

Trecho da saída do painel:

```json
{"id":"P1","papel":"central","nome":"Luan Ribeiro Brandão","idade":19,"cidade":"Brasília","uf":"DF","classe":"C1","aparelho":"Android","tema":"usa o básico","jeito":"repara no visual primeiro"}
```

## Limites

- Painel sintético levanta hipóteses. Não mede mercado, não serve para análise dentro de um segmento e não substitui pesquisa com gente real.
- As pessoas não existem. Não use como depoimento, avaliação ou conta falsa.
- Os dados de contato são fictícios, mas um telefone pode coincidir com um número real. Não dispare SMS nem WhatsApp.
- Parte dos pesos é estimativa. Veja [references/fontes.md](references/fontes.md).
