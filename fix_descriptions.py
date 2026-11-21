#!/usr/bin/env python3
"""Section 2: correct EH module descriptions and title/H1 wording."""
import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
EH = os.path.join(ROOT, "ethical-hacking-site")

CARDS = [
    ("module-1.html",
     "Foundations",
     "Information-security foundations — CIA, AAA, risk and STRIDE, hacker classes, the kill chain and penetration testing.",
     "1.1 Security & hacking concepts", "1.2 Pentest & frameworks"),
    ("module-2.html",
     "Recon & Malware",
     "Reconnaissance, scanning and enumeration, malware, Trojans and social engineering; proxy versus packet filtering.",
     "2.1 Recon & scanning", "2.2 Malware & social engineering"),
    ("module-3.html",
     "Sniffing & MITM",
     "Vulnerability resources and exploit databases, sniffing, MITM, ARP/DNS/DHCP spoofing, DoS and brute force.",
     "3.1 Vulnerabilities & exploits", "3.2 Sniffing, MITM & DoS"),
    ("module-4.html",
     "Defence & Web",
     "Network and system defence — routers, firewalls, honeypots, IDS/IPS; SQLi, XSS, buffer overflow, incident response.",
     "4.1 Network/system defence", "4.2 Web attacks & response"),
    ("module-5.html",
     "Tracks & PrivEsc",
     "Covering tracks — event logging and log attacks, hiding evidence, password cracking and privilege escalation.",
     "5.1 Logs & anti-forensics", "5.2 Password & PrivEsc"),
]

def main():
    idx = os.path.join(EH, "index.html")
    s = open(idx).read()
    for file, title, desc, tag1, tag2 in CARDS:
        pat = re.compile(r'(<a class="mcard"[^>]*href="' + re.escape(file) + r'".*?</a>)', re.S)
        m = pat.search(s)
        if not m:
            print("card not found", file)
            continue
        card = m.group(1)
        card = re.sub(r'<h3>.*?</h3>', f'<h3>{title}</h3>', card, count=1, flags=re.S)
        card = re.sub(r'<p class="desc">.*?</p>', f'<p class="desc">{desc}</p>', card, count=1, flags=re.S)
        card = re.sub(r'<div class="mods">.*?</div>',
                      f'<div class="mods"><span>{tag1}</span><span>{tag2}</span></div>',
                      card, count=1, flags=re.S)
        s = s.replace(card, m.group(1), 1)
    open(idx, "w").write(s)

    # home subject card
    home = os.path.join(ROOT, "index.html")
    s = open(home).read()
    i = s.find('href="ethical-hacking-site/index.html"')
    block = s[i:i + 1200]
    end = block.find('</a>')
    if end > 0:
        block = block[:end]
        new = re.sub(r'<p class="desc">.*?</p>',
                     '<p class="desc">Foundations and pentesting, reconnaissance and malware, sniffing and MITM, network defence and web attacks, plus log tampering and privilege escalation.</p>',
                     block, count=1, flags=re.S)
        new = re.sub(r'<div class="mods">.*?</div>',
                     '<div class="mods"><span>M1 Foundations</span><span>M2 Recon &amp; Malware</span><span>M3 Sniffing &amp; MITM</span><span>M4 Defence &amp; Web</span><span>M5 Tracks &amp; PrivEsc</span></div>',
                     new, count=1, flags=re.S)
        s = s.replace(block, new, 1)
    open(home, "w").write(s)

    # title / h1 consistency for the two mismatched EH modules
    for file, title in [
        ("module-2.html", "Module 2 · Reconnaissance, Malware & Social Engineering"),
        ("module-3.html", "Module 3 · Vulnerability Resources, Sniffing, MITM & Network Attacks"),
    ]:
        p = os.path.join(EH, file)
        s = open(p).read()
        s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1, flags=re.S)
        h1 = title.split(" · ", 1)[1]
        s = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + h1 + m.group(2), s, count=1, flags=re.S)
        open(p, "w").write(s)
    print("EH index cards, home subject card and EH title/H1 updated")

if __name__ == "__main__":
    main()
