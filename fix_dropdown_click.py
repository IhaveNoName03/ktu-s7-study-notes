#!/usr/bin/env python3
"""TDD item 3: remember how the dropdown opened so hover+click pins it open."""
import glob, os
ROOT = os.path.dirname(os.path.abspath(__file__))

OLD = '''  var modddTimer=null;
  function applyCloseModdd(){'''
NEW = '''  var modddTimer=null;
  var openedBy=null;                 // "hover" | "click" | "focus"
  function applyCloseModdd(){'''

OLD2 = '''    modBtn.addEventListener("click",function(e){ e.stopPropagation();
      if(moddd.classList.contains("open")){ closeModddNow(); return; }
      openModdd(); });
    moddd.addEventListener("mouseenter",openModdd);
    moddd.addEventListener("mouseleave",closeModdd);
    moddd.addEventListener("focusin",openModdd);'''
NEW2 = '''    modBtn.addEventListener("click",function(e){ e.stopPropagation();
      if(moddd.classList.contains("open") && openedBy==="click"){ closeModddNow(); return; }
      openedBy="click"; openModdd(); });          // click pins a hover-opened menu
    moddd.addEventListener("mouseenter",function(){
      if(!moddd.classList.contains("open")) openedBy="hover";
      openModdd();
    });
    moddd.addEventListener("mouseleave",closeModdd);
    moddd.addEventListener("focusin",function(){
      if(!moddd.classList.contains("open")) openedBy="focus";
      openModdd();
    });'''

for p in glob.glob(os.path.join(ROOT, "*", "assets", "app.js")):
    s = open(p, encoding="utf-8").read()
    orig = s
    for a, b in ((OLD, NEW), (OLD2, NEW2)):
        if a not in s:
            print("MISSING", p, a[:50])
        s = s.replace(a, b, 1)
    if s != orig:
        open(p, "w", encoding="utf-8").write(s)
        print("updated", p)
