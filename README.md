# Skills

Skills para Claude, feitas por Rafael Brito.

## Catálogo

| Skill | O que faz |
|---|---|
| [personas-sinteticas-brasil](skills/personas-sinteticas-brasil) | Personas brasileiras com pesos do IBGE e da ABEP para testar o que você cria |

## Instalação

No Claude Code:

```
/plugin marketplace add rafaelbrittodev/skills
/plugin install rafa-skills@rafa-skills
```

Ou copie a pasta de uma skill para `~/.claude/skills/`.

No app Claude: compacte a pasta da skill em `.zip` e envie na área de skills, se o seu plano permitir.

## Como adicionar uma skill

1. Copie `template/` para `skills/nome-da-skill/` (minúsculas e hífens).
2. Preencha o `SKILL.md`. O `name` deve ser igual ao nome da pasta.
3. Acrescente a skill no catálogo acima e em `.claude-plugin/marketplace.json`.
4. Rode `python3 scripts/validar.py`.

## Licença

[MIT](LICENSE)
