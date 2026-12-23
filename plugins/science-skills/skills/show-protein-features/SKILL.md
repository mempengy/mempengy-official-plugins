---
name: show-protein-features
description: Show a protein's features (domains, sites, modifications, variants, regions) along its sequence in an interactive EBI ProtVista viewer. Use when the user asks to see, plot or visualize protein features or annotations, for a UniProt accession or for their own sequence and feature list.
---

# Show protein features

Build one HTML file with ProtVista and the data inside it, then show it with `show_frame`. The page opens from `file://` and needs no network.

`<skill-dir>` is the folder that holds this file. In Mempengy Work, a skill at `/skills/<rest>` is at `$PENGY_SKILLS/<rest>` for shell commands.

## 1. Get the data

The page needs the sequence and the features. Never invent either one.

- **UniProt accession:** save the Proteins API response. The script reads it as it is.

  ```bash
  curl -sf -H 'Accept: application/json' https://www.ebi.ac.uk/proteins/api/features/P05067 -o P05067.json
  ```

- **The user's own data:** write it in this shape. Positions start at 1 and include both ends. Only `type`, `start` and `end` are required for a feature.

  ```json
  {
    "title": "My kinase",
    "accession": "my-kinase",
    "sequence": "MKTAYIAKQRQISFVKSHFSRQ",
    "features": [
      { "type": "DOMAIN", "start": 3, "end": 15, "description": "Kinase", "category": "DOMAINS_AND_SITES" },
      { "type": "MOD_RES", "start": 8, "end": 8, "description": "Phosphoserine", "category": "PTM" }
    ]
  }
  ```

  UniProt type codes such as `DOMAIN`, `BINDING` or `HELIX` get ProtVista's usual shapes and colors. Each `category` becomes a row and each `type` a track in it.

A large entry can have thousands of features, mostly variants. If the user asked about part of the annotation, keep only those features.

## 2. Build the page

Write the output into the chat's folder.

```bash
python3 <skill-dir>/scripts/build_page.py P05067.json -o protein-features/P05067.html
```

The script prints how many features it drew and skipped. Tell the user if it skipped any.

## 3. Show it

Call `show_frame` with `path` set to the HTML file and a short `title`. The page holds all of its dependencies, so pass no `files`. Leave `height` out. If `show_frame` is not loaded yet, load the `visuals` tool group first.

If there is no `show_frame` tool, give the user the path of the HTML file to open in a browser.

You cannot see the frame, so report what you put in it, not how it looks.

## Limits

Variants are drawn as plain features, without ProtVista's consequence filters. There is no 3D structure panel, because it needs the network.
