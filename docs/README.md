# Design document

`AG-ONE-Safe-Design.md` is the source; `AG-ONE-Safe-Design.docx` is the Word
version built from it. It has seven sections and nothing else:

1. Introduction
2. High Level Diagram
3. Low Level Diagram
4. Technical Flow Diagram and Details
5. DB Changes
6. Resource Management Based on PRD
7. End to End Delivery Plan with Bullets

The diagrams it embeds come from `../diagrams/exports`, so regenerate those
first if the diagrams have changed:

```bash
diagrams/export.sh      # refresh the PNGs (needs draw.io desktop)
docs/build.sh           # rebuild the .docx (needs pandoc)
```
