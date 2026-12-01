#!/usr/bin/env python3
"""TDD item 6: resolve subject folder from folder, file and pretty URLs."""
import glob, os
ROOT = os.path.dirname(os.path.abspath(__file__))

OLD = '''  function subject() {
    var parts = location.pathname.split("/").filter(Boolean);
    /* .../<subject-folder>/<page>.html  -> the folder */
    return parts.length >= 2 ? parts[parts.length - 2] : "root";
  }'''
NEW = '''  var SUBJECTS = ["ethical-hacking-site", "machine-learning-site",
                  "renewable-energy-site", "industrial-safety-site"];
  function subject() {
    var parts = location.pathname.split("/").filter(Boolean);
    /* Prefer a known subject folder: works for /folder/, /folder/page.html
       and GitHub Pages pretty URLs without .html. */
    for (var i = parts.length - 1; i >= 0; i--) {
      var p = parts[i].replace(/\\.html$/, "");
      if (SUBJECTS.indexOf(p) > -1) return p;
    }
    for (var j = parts.length - 1; j >= 0; j--) {
      if (!/\\.html$/.test(parts[j])) return parts[j];
    }
    return "root";
  }'''

OLD2 = '''  function init() { mountToggle(); mountIndex(); }'''
NEW2 = '''  window.ReadProgress = { subject: subject, page: page };

  function init() { mountToggle(); mountIndex(); }'''

for p in glob.glob(os.path.join(ROOT, "*", "assets", "read-progress.js")):
    s = open(p, encoding="utf-8").read()
    orig = s
    for a, b in ((OLD, NEW), (OLD2, NEW2)):
        if a not in s:
            print("MISSING", p, a[:40])
        s = s.replace(a, b, 1)
    if s != orig:
        open(p, "w", encoding="utf-8").write(s)
        print("updated", p)
