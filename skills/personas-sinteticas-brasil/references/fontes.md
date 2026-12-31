# Fontes dos pesos

Consultadas em dez/2026. Para atualizar, troque as tabelas no topo de `scripts/gerar.py`.

| Dado | Valor usado | Fonte |
|---|---|---|
| Idade e sexo | 203.080.756 pessoas em faixas de 5 anos | IBGE, Censo 2022 (Anuário Estatístico 2024, tab. 2.1.1.2) |
| População por UF | totais por estado | IBGE, Censo 2022 (a soma bate com o total acima) |
| Escolaridade, 25+ | 35,2 / 14,0 / 32,3 / 18,4% | IBGE, Censo 2022 |
| Superior por sexo | 15,8% homens, 20,7% mulheres | IBGE, Censo 2022 |
| Classe por região | tabela por região | ABEP, Critério Brasil 2022 (domicílios) |
| Uso de internet | 90,5% no total, 74,5% em 60+, 84,4% de 10 a 13 | IBGE, PNAD Contínua TIC 2025 |
| Android e iPhone | 78 / 22% | StatCounter, Brasil, jul/2026 (acessos, não pessoas) |

## O que é estimativa

- Internet de 14 a 59 anos (95%): derivado dos totais acima.
- Como a escolaridade varia com idade e classe, e o iPhone com a classe: a direção é estimada e o total é calibrado para bater com a fonte.
- Escolaridade abaixo de 25 anos, distribuição dentro de 70 a 90 anos, cidades, nomes por geração e sobrenomes: aproximações.
- Tema, motivo, trava e uso do painel: sorteio uniforme para dar variedade. Não representam frequência real.
- Campos de `--extra`: pesos definidos por quem pede.

Por padrão entram só pessoas de 18 a 90 anos que usam internet, então os totais diferem um pouco dos da população. Com `--incluir-offline`, batem.

## Por que o painel é montado assim

- Usuários sintéticos tendem a respostas rasas e favoráveis demais: servem para hipótese, não para decisão final (Nielsen Norman Group, "Synthetic Users").
- Respostas de LLM ficam muito mais presas à descrição da persona do que as de pessoas reais (arXiv 2611.27449), e a persona pode sair estereotipada (arXiv 2602.03334). Por isso atitude e demografia são sorteadas separadamente.
