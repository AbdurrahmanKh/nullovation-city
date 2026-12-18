# ProseMirror in the city

`src/js/05-prosemirror.js` is ProseMirror, the editing engine the description area writes with (0.3.34), bundled once from
`entry.js` here. It is MIT licensed; the licence is at the top of the bundle. It never updates by itself: build it
again only to take a newer version on purpose.

To build it again, in an empty folder outside the repo:

1. `npm install --ignore-scripts esbuild prosemirror-model prosemirror-state prosemirror-view prosemirror-transform prosemirror-inputrules prosemirror-keymap prosemirror-history prosemirror-commands prosemirror-schema-list prosemirror-tables`
2. `python tools/prosemirror/build.py <that folder>` from the repo's root.

It writes `src/js/05-prosemirror.js`: the licence, the versions it was built from, and the bundle, minified, with every
character outside ASCII escaped, as `build.py` refuses an em or en dash. Built at 0.3.34 from prosemirror-model
1.25.13, -state 1.4.4, -view 1.44.4, -transform 1.13.0, -inputrules 1.7.0, -keymap 1.2.3, -history 1.5.3, -commands
1.7.2, -schema-list 1.6.1 and -tables 1.8.5, with orderedmap 2.1.1, rope-sequence 1.3.4 and w3c-keyname 2.2.8: 240 KB.
