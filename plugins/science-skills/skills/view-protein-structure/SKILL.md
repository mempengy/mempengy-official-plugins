---
name: view-protein-structure
description: Show a 3D protein or molecular structure in an interactive Mol* viewer. Use when the user asks to view, show or visualize a structure, for a PDB ID, a UniProt accession (AlphaFold model) or their own structure file (mmCIF, BinaryCIF, PDB, SDF, MOL2 and others).
---

# View protein structure

Build one HTML file with Mol* and the structure inside it, then show it with `show_frame`. The page opens from `file://` and needs no network.

`<skill-dir>` is the folder that holds this file. In Mempengy Work, a skill at `/skills/<rest>` is at `$PENGY_SKILLS/<rest>` for shell commands.

## 1. Get the structure file

Never write or edit coordinates yourself.

- **The user's own file:** use it as it is.
- **PDB ID:** download the BinaryCIF file, which is the smallest.

  ```bash
  curl -sf https://models.rcsb.org/1CRN.bcif -o 1CRN.bcif
  ```

- **UniProt accession:** look up the AlphaFold model, then download the file at `cifUrl`. Take the mmCIF file rather than the PDB file, so that the viewer can color the model by confidence (pLDDT).

  ```bash
  curl -sf https://alphafold.ebi.ac.uk/api/prediction/P05067
  ```

If that download is refused, RCSB serves a copy of many AlphaFold models at `https://models.rcsb.org/AF_AF<accession>F1.bcif` (it may be an older model version).

  ```bash
  curl -sf https://models.rcsb.org/AF_AFP05067F1.bcif -o AF_P05067.bcif
  ```

Tell the user whether they are looking at an experimental structure or a prediction. A UniProt accession can also have experimental PDB entries, so ask which one they want if it matters.

## 2. Build the page

Write the output into the chat's folder.

```bash
python3 <skill-dir>/scripts/build_page.py 1CRN.bcif -o protein-structure/1CRN.html --title "Crambin (PDB 1CRN)"
```

## 3. Show it

Call `show_frame` with `path` set to the HTML file, a short `title` and `height: 600`. The page holds all of its dependencies, so pass no `files`. If `show_frame` is not loaded yet, load the `visuals` tool group first.

If there is no `show_frame` tool, give the user the path of the HTML file to open in a browser.

You cannot see the frame, so report what you put in it, not how it looks.

## Limits

The page holds one structure. It does not superpose structures, highlight residues in advance or load density maps.
