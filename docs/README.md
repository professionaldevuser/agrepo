# Design document

`AG-ONE-Safe-Design.md` is the source and `AG-ONE-Safe-Design.docx` is the Word
version built from it. It is a summary, held to six pages, with six sections:

1. Introduction
2. High Level Diagram
3. Technical Flow Diagram and Details
4. DB Changes
5. Resource Management Based on PRD
6. End to End Delivery Plan with Bullets

The low level views are not in the document. They live in the diagram set at
`../diagrams`, which the document points to.

To rebuild it:

```bash
diagrams/export.sh          # refresh the diagram images (needs draw.io desktop)
python3 docs/make_reference.py   # rebuild the compact Word styles (needs pandoc)
docs/build.sh               # rebuild the .docx (needs pandoc)
```

`reference.docx` is what keeps the document inside six pages: it sets the page
margins, the body and table type sizes and the paragraph spacing. To check the
page count after a change:

```bash
soffice --headless --convert-to pdf --outdir /tmp docs/AG-ONE-Safe-Design.docx
pdfinfo /tmp/AG-ONE-Safe-Design.pdf | grep -i pages
```
