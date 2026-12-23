# Mempengy Science Skills

Mempengy Work science skills marketplace

## Install

In Claude Code:

```
/plugin marketplace add mempengy/mempengy-science-skills
/plugin install science-skills@mempengy-science-skills
```

## Skills

| Skill | What it does |
| --- | --- |
| `show-protein-features` | Builds a self-contained HTML page with [EBI ProtVista](https://github.com/ebi-webcomponents/protvista) and shows it with `show_frame` |
| `view-protein-structure` | Builds a self-contained HTML page with [Mol*](https://molstar.org) and shows it with `show_frame` |

## Layout

```
.claude-plugin/marketplace.json     lists the plugins in this marketplace
plugins/science-skills/
  .claude-plugin/plugin.json        plugin manifest
  skills/<skill-name>/SKILL.md      one folder for each skill
tools/protvista-bundle/             rebuilds the bundled ProtVista script
tools/molstar-bundle/               copies the Mol* viewer into its skill
```

## Add a skill

1. Create a folder in `plugins/science-skills/skills/` with a `SKILL.md` in it.
2. In its frontmatter, set `name` to the folder name and write the `description`.
3. Raise `version` in `plugin.json`. Installed copies update only when it changes.
4. Validate:

```bash
claude plugin validate --strict .
claude plugin validate --strict plugins/science-skills
```

To add another plugin, create `plugins/<plugin-name>/` with the same layout and add it to `marketplace.json`.

## Update ProtVista

Change the version in `tools/protvista-bundle/package.json`, then run these in that folder:

```bash
npm install
```

```bash
npm run build
```

Test the page again, and update `assets/THIRD-PARTY-LICENSES.txt` if the dependencies changed.

## Update Mol*

Change the version in `tools/molstar-bundle/package.json`, then run `npm install` and `npm run build` in that folder. Test the page again.

## License

[MIT](LICENSE). The bundled third-party software keeps its own licenses, listed in `THIRD-PARTY-LICENSES.txt` in each skill's `assets/` folder.
