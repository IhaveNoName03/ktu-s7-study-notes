#!/usr/bin/env python3
"""TDD item 8: code hygiene in app.js and helper scripts."""
import glob, os
ROOT = os.path.dirname(os.path.abspath(__file__))

OLD_BRAND = '''      b.innerHTML = '<span class="mark"></span><span class="name">' + name + '</span>' +
        (subj ? '<span class="sep">/</span><span class="subj">' + subj + '</span>' : '');
    }
  /* ---------- Motion layer'''
NEW_BRAND = '''      b.textContent = "";
      var mark = document.createElement("span"); mark.className = "mark"; b.appendChild(mark);
      var nm = document.createElement("span"); nm.className = "name"; nm.textContent = name; b.appendChild(nm);
      if (subj) {
        var sep = document.createElement("span"); sep.className = "sep"; sep.textContent = "/"; b.appendChild(sep);
        var sj = document.createElement("span"); sj.className = "subj"; sj.textContent = subj; b.appendChild(sj);
      }
    }
  })();
  /* ---------- Motion layer'''

OLD_TOC = '''      if (!h.id) h.id = "sec-" + i;'''
NEW_TOC = '''      if (!h.id) {
        var n = 0, id;
        do { id = "toc-" + (++n); } while (document.getElementById(id));
        h.id = id;
      }'''

for p in glob.glob(os.path.join(ROOT, "*", "assets", "app.js")):
    s = open(p, encoding="utf-8").read()
    orig = s
    for a, b in ((OLD_BRAND, NEW_BRAND), (OLD_TOC, NEW_TOC)):
        if a not in s:
            print("MISSING", p, a[:50])
        s = s.replace(a, b, 1)
    if s != orig:
        open(p, "w", encoding="utf-8").write(s)
        print("updated", p)

# unused imports
for p, old, new in [
    ('repair_main.py', 'import glob, os, re\n', 'import glob, os\n'),
    ('sync_shared.py', 'import filecmp, glob, os, shutil, sys\n', 'import filecmp, os, shutil, sys\n'),
]:
    path = os.path.join(ROOT, p)
    s = open(path, encoding="utf-8").read()
    if old in s:
        open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))
        print("cleaned import", p)
    else:
        print("import pattern missing", p)
