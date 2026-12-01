#!/usr/bin/env python3
"""Keep the Modules dropdown open long enough to move the pointer into it.

Two causes: a 10px CSS gap between the button and panel, and an immediate
mouseleave close. Add a hover bridge and a short close delay, all local to
the subject copies so a subject still stands alone.
"""
import glob, os

ROOT = os.path.dirname(os.path.abspath(__file__))

OLD_JS = '''  var moddd=document.querySelector(".moddd");
  var modBtn=document.querySelector(".moddd-btn");
  function openModdd(){ if(moddd){moddd.classList.add("open"); if(modBtn)modBtn.setAttribute("aria-expanded","true");}
    var tp=document.querySelector(".theme-panel"); if(tp)tp.classList.remove("show");
    var tb=document.querySelector(".theme-toggle"); if(tb)tb.setAttribute("aria-expanded","false"); }
  function closeModdd(){ if(moddd){moddd.classList.remove("open"); if(modBtn)modBtn.setAttribute("aria-expanded","false");} }
  if(moddd && modBtn){
    modBtn.addEventListener("click",function(e){ e.stopPropagation(); var o=moddd.classList.toggle("open");
      modBtn.setAttribute("aria-expanded",o?"true":"false");
      if(o){ var tp=document.querySelector(".theme-panel"); if(tp)tp.classList.remove("show");
             var tb=document.querySelector(".theme-toggle"); if(tb)tb.setAttribute("aria-expanded","false"); } });
    moddd.addEventListener("mouseenter",openModdd);
    moddd.addEventListener("mouseleave",closeModdd);
    document.addEventListener("click",function(e){ if(moddd.classList.contains("open") && !moddd.contains(e.target)) closeModdd(); });
    document.addEventListener("keydown",function(e){ if(e.key==="Escape") closeModdd(); });
  }'''

NEW_JS = '''  var moddd=document.querySelector(".moddd");
  var modBtn=document.querySelector(".moddd-btn");
  var modddTimer=null;
  function applyCloseModdd(){ if(moddd){moddd.classList.remove("open"); if(modBtn)modBtn.setAttribute("aria-expanded","false");} }
  function openModdd(){ if(modddTimer){clearTimeout(modddTimer); modddTimer=null;}
    if(moddd){moddd.classList.add("open"); if(modBtn)modBtn.setAttribute("aria-expanded","true");}
    var tp=document.querySelector(".theme-panel"); if(tp)tp.classList.remove("show");
    var tb=document.querySelector(".theme-toggle"); if(tb)tb.setAttribute("aria-expanded","false"); }
  function closeModdd(){ if(modddTimer)clearTimeout(modddTimer); modddTimer=setTimeout(applyCloseModdd,260); }
  function closeModddNow(){ if(modddTimer){clearTimeout(modddTimer); modddTimer=null;} applyCloseModdd(); }
  if(moddd && modBtn){
    modBtn.addEventListener("click",function(e){ e.stopPropagation();
      if(moddd.classList.contains("open")){ closeModddNow(); return; }
      openModdd(); });
    moddd.addEventListener("mouseenter",openModdd);
    moddd.addEventListener("mouseleave",closeModdd);
    document.addEventListener("click",function(e){ if(moddd.classList.contains("open") && !moddd.contains(e.target)) closeModddNow(); });
    document.addEventListener("keydown",function(e){ if(e.key==="Escape") closeModddNow(); });
  }'''

CSS_ANCHOR = '  .moddd.open .moddd-panel{opacity:1;visibility:visible;transform:translateY(0)}'
CSS_BRIDGE = CSS_ANCHOR + '''
  /* Hover bridge across the 10px gap so the panel does not vanish on the way */
  @media (min-width:861px){
    .moddd.open::after{content:"";position:absolute;top:100%;right:0;width:250px;height:14px;z-index:69}
  }'''

for p in glob.glob(os.path.join(ROOT, "*", "assets", "app.js")):
    s = open(p, encoding="utf-8").read()
    if OLD_JS not in s:
        print("JS pattern not found", p)
        continue
    open(p, "w", encoding="utf-8").write(s.replace(OLD_JS, NEW_JS, 1))
    print("JS updated", p)

for p in glob.glob(os.path.join(ROOT, "*", "assets", "styles.css")):
    s = open(p, encoding="utf-8").read()
    if CSS_ANCHOR not in s or "Hover bridge across the 10px gap" in s:
        print("CSS skipped", p)
        continue
    open(p, "w", encoding="utf-8").write(s.replace(CSS_ANCHOR, CSS_BRIDGE, 1))
    print("CSS updated", p)
