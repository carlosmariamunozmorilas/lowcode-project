"""List what each form in a template sends, so a redesign can be checked against it.

Written by Claude Code (13 Dec 2026) for the Week 6 Tailwind experiment
(Sheet item 45, option C). Prints every <form> tag's method and action, and
every name / id / for attribute, in order. Run it on the two templates before
and after the redesign and compare the two outputs: they must be identical,
or the form posts fields the route does not read.

    python docs/evidence/session06/tailwind-experiment/list_form_fields.py templates/login.html templates/action_form.html
"""
import re
import sys

FORM = re.compile(r"<form\b[^>]*>", re.S)
ATTR = re.compile(r'\b(method|action|name|id|for)="([^"]*)"')

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    print(f"== {path}")
    for form in FORM.findall(text):
        print("form", " ".join(f'{k}="{v}"' for k, v in ATTR.findall(form) if k in ("method", "action")))
    body = FORM.sub("", text)
    for key, value in ATTR.findall(body):
        print(f"{key}={value}")
