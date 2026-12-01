#!/usr/bin/env python3
"""Align runtime nav (app.js) with site.json: canonical labels, correct grouping/active state."""
import glob, os
ROOT = os.path.dirname(os.path.abspath(__file__))
files = glob.glob(os.path.join(ROOT, "*", "assets", "app.js"))

OLD_ML = 'ml:[["index.html","Home"],["module-1.html","M1"],["module-2.html","M2"],["module-3.html","M3"],["module-4.html","M4"],["module-5.html","M5"],'
NEW_ML = 'ml:[["index.html","Home"],["module-1.html","M1 · Paradigms"],["module-2.html","M2 · Supervised"],["module-3.html","M3 · NN & SVM"],["module-4.html","M4 · Unsupervised"],["module-5.html","M5 · Classification"],'
OLD_EH = 'eh:[["index.html","Home"],["module-1.html","M1"],["module-2.html","M2"],["module-3.html","M3"],["module-4.html","M4"],["module-5.html","M5"],'
NEW_EH = 'eh:[["index.html","Home"],["module-1.html","M1 · Foundations"],["module-2.html","M2 · Recon & Malware"],["module-3.html","M3 · Sniffing & MITM"],["module-4.html","M4 · Defence & Web"],["module-5.html","M5 · Tracks & PrivEsc"],'

OLD_GROUP = '''    var topicItems=items.slice(1,-2), examItems=items.slice(-2);
    var modLinks='<div class="moddd-label">Topic notes</div>'+topicItems.map(function(it){return navLink(it,false);}).join("")+
      '<div class="moddd-label">Exam resources</div>'+examItems.map(function(it){return navLink(it,it[0]==="exam-hub.html");}).join("");'''
NEW_GROUP = '''    var isExam=function(href){return /exam-guide|question-bank|solved-papers|exam-hub|m-t1|papers\\.html/.test(href);};
    var topicItems=items.filter(function(it){return it[0]!=="index.html" && !isExam(it[0]);});
    var examItems=items.filter(function(it){return it[0]!=="index.html" && isExam(it[0]);});
    var modLinks='<div class="moddd-label">Topic notes</div>'+topicItems.map(function(it){return navLink(it,false);}).join("")+
      '<div class="moddd-label">Exam resources</div>'+examItems.map(function(it){return navLink(it,it[0]==="exam-guide.html");}).join("");'''

OLD_ACTIVE = '''    else if(file.indexOf("exam-")===0) activeHref="exam-hub.html";
    else if(file==="m-t1.html") activeHref="m-t1.html";
    else if(file==="exam-guide.html"||file==="question-bank.html"||file==="solved-papers.html") activeHref=file;'''
NEW_ACTIVE = '''    else if(file==="exam-guide.html"||file==="question-bank.html"||file==="solved-papers.html") activeHref=file;
    else if(file==="m-t1.html") activeHref="m-t1.html";
    else if(file.indexOf("exam-")===0) activeHref="exam-hub.html";'''

for p in files:
    s = open(p, encoding="utf-8").read()
    before = s
    s = s.replace(OLD_ML, NEW_ML).replace(OLD_EH, NEW_EH)
    s = s.replace(OLD_GROUP, NEW_GROUP).replace(OLD_ACTIVE, NEW_ACTIVE)
    if s != before:
        open(p, "w", encoding="utf-8").write(s)
        print("updated", p)
    else:
        print("NO CHANGE", p)
