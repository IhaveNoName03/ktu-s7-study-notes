#!/usr/bin/env python3
"""Finish item 8: move the brand IIFE closer from after the motion IIFE to before it."""
import os
ROOT = os.path.dirname(os.path.abspath(__file__))
OLD = '''    // Links navigate immediately — fast, reliable, back-button-safe.
  })();

  })();

  /* ---------- Math typesetting'''
NEW = '''    // Links navigate immediately — fast, reliable, back-button-safe.
  })();

  /* ---------- Math typesetting'''
for sub in ('ethical-hacking-site', 'industrial-safety-site', 'renewable-energy-site'):
    p = os.path.join(ROOT, sub, 'assets', 'app.js')
    s = open(p, encoding='utf-8').read()
    if OLD in s:
        open(p, 'w', encoding='utf-8').write(s.replace(OLD, NEW, 1))
        print('fixed', sub)
    else:
        print('pattern missing', sub)
