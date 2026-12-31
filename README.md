# Skills

Skills para Claude, feitas por Rafael Brito.

## Catálogo

| Skill | O que faz |
|---|---|
| [personas-sinteticas-brasil](skills/personas-sinteticas-brasil) | Personas brasileiras com pesos do IBGE e da ABEP para testar o que você cria |

## Instalação

Cada skill é instalada separadamente.

### Claude Code, pelo marketplace

Adicione o repositório uma vez:

```
/plugin marketplace add rafaelbrittodev/skills
```

Depois instale só a skill que quiser:

```
/plugin install personas-sinteticas-brasil@rafa-skills
```

### Claude Code, copiando a pasta

```bash
git clone --depth 1 https://github.com/rafaelbrittodev/skills.git
mkdir -p ~/.claude/skills
cp -r skills/skills/personas-sinteticas-brasil ~/.claude/skills/
```

Use um dos dois caminhos, para a skill não aparecer duas vezes.

### App Claude

Compacte a pasta da skill em `.zip` e envie na área de skills, se o seu plano permitir.

## Como adicionar uma skill

1. Copie `template/` para `skills/nome-da-skill/` (minúsculas e hífens).
2. Preencha o `SKILL.md`. O `name` deve ser igual ao nome da pasta.
3. Acrescente a skill no catálogo, o comando de instalação dela e uma entrada própria em `plugins` no `.claude-plugin/marketplace.json`.
4. Rode `python3 scripts/validar.py`. A GitHub Action repete essa checagem a cada envio.

## Licença

[MIT](LICENSE)
