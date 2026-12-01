#!/usr/bin/env python3
"""Second pass: panel hover/focus cancels close; no fade-out race."""
import glob, os
ROOT = os.path.dirname(os.path.abspath(__file__))

OLD = '''  var moddd=document.querySelector(".moddd");
  var modBtn=document.querySelector(".moddd-btn");
  var modddTimer=null;'''
NEW = '''  var moddd=document.querySelector(".moddd");
  var modBtn=document.querySelector(".moddd-btn");
  var modPanel=document.querySelector(".moddd-panel");
  var modddTimer=null;'''

OLD2 = '''  function closeModdd(){ if(modddTimer)clearTimeout(modddTimer); modddTimer=setTimeout(applyCloseModdd,260); }'''
NEW2 = '''  function closeModdd(){ if(modddTimer)clearTimeout(modddTimer); modddTimer=setTimeout(applyCloseModdd,400); }'''

OLD3 = '''    moddd.addEventListener("mouseenter",openModdd);
    moddd.addEventListener("mouseleave",closeModdd);'''
NEW3 = '''    moddd.addEventListener("mouseenter",openModdd);
    moddd.addEventListener("mouseleave",closeModdd);
    moddd.addEventListener("focusin",openModdd);
    moddd.addEventListener("focusout",closeModdd);
    if(modPanel){
      modPanel.addEventListener("mouseenter",openModdd);
      modPanel.addEventListener("mouseleave",closeModdd);
    }'''

OLD_CSS = 'transition:opacity .2s ease,transform .2s ease,visibility .2s ease}'
NEW_CSS = 'transition:opacity .16s ease,transform .16s ease}'

for p in glob.glob(os.path.join(ROOT, "*", "assets", "app.js")):
    s = open(p, encoding="utf-8").read()
    orig = s
    for a, b in ((OLD, NEW), (OLD2, NEW2), (OLD3, NEW3)):
        if a not in s:
            print("MISSING JS pattern", p, a[:40])
        s = s.replace(a, b, 1)
    if s != orig:
        open(p, "w", encoding="utf-8").write(s)
        print("JS updated", p)

for p in glob.glob(os.path.join(ROOT, "*", "assets", "styles.css")):
    s = open(p, encoding="utf-8").read()
    if OLD_CSS in s:
        open(p, "w", encoding="utf-8").write(s.replace(OLD_CSS, NEW_CSS, 1))
        print("CSS updated", p)
