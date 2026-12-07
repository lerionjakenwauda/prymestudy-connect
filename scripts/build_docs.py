#!/usr/bin/env python3
"""Build the public static documentation from the Connect repository contract."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json
import posixpath
import re
import shutil
import markdown
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "docs"
REPO = "https://github.com/lerionjakenwauda/prymestudy-connect"
GROUPS = {
    "Start here": [
        ("index.html", "Overview", None),
        ("docs/GETTING_STARTED.html", "Quickstart", "docs/GETTING_STARTED.md"),
        ("docs/INTEGRATION_WALKTHROUGH.html", "Connect a student portal", "docs/INTEGRATION_WALKTHROUGH.md"),
        ("docs/ENVIRONMENTS.html", "Environments", "docs/ENVIRONMENTS.md"),
    ],
    "Integration guides": [
        ("docs/AUTHENTICATION.html", "Authentication & keys", "docs/AUTHENTICATION.md"),
        ("docs/SSO.html", "Single sign-on", "docs/SSO.md"),
        ("docs/SIS_AND_LMS.html", "Students, courses & enrollments", "docs/SIS_AND_LMS.md"),
        ("docs/ACADEMIC_MAPPING.html", "Academic mappings", "docs/ACADEMIC_MAPPING.md"),
        ("docs/INTEGRATION_COVERAGE.html", "Scopes & coverage", "docs/INTEGRATION_COVERAGE.md"),
        ("docs/WEBHOOKS.html", "Webhooks", "docs/WEBHOOKS.md"),
        ("docs/ERRORS.html", "Errors & retries", "docs/ERRORS.md"),
    ],
    "API & SDKs": [
        ("api/index.html", "API reference", None),
        ("sdk/php/README.html", "PHP / Laravel", "sdk/php/README.md"),
        ("sdk/typescript/README.html", "TypeScript / Node.js", "sdk/typescript/README.md"),
        ("sdk/python/README.html", "Python", "sdk/python/README.md"),
        ("examples/raw-http/README.html", "Raw HTTPS", "examples/raw-http/README.md"),
        ("docs/PROTOCOL.html", "Protocol", "docs/PROTOCOL.md"),
        ("docs/VERSIONING.html", "Versioning", "docs/VERSIONING.md"),
    ],
    "Production": [
        ("docs/PARTNER_CERTIFICATION.html", "Partner certification", "docs/PARTNER_CERTIFICATION.md"),
        ("docs/PRODUCTION_READINESS.html", "Production readiness", "docs/PRODUCTION_READINESS.md"),
        ("docs/OPERATIONS.html", "Operations & rotation", "docs/OPERATIONS.md"),
        ("docs/PUBLISHING.html", "Package publishing", "docs/PUBLISHING.md"),
        ("SECURITY.html", "Security policy", "SECURITY.md"),
        ("docs/DOCUMENTATION_HOSTING.html", "Documentation hosting", "docs/DOCUMENTATION_HOSTING.md"),
    ],
}
PAGES = {p: (title, src, group) for group, entries in GROUPS.items() for p,title,src in entries}
SOURCE = {src:p for p,(_,src,_) in PAGES.items() if src}
SOURCE["README.md"] = "index.html"
def relative(page, target):
    return posixpath.relpath(target, posixpath.dirname(page) or ".")

def fix_links(body, source, page):
    def change(match):
        href = match.group(1)
        u = urlsplit(href)
        if u.scheme or u.netloc or not u.path or u.path.startswith("/"):
            return match.group(0)
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source),u.path))
        target = SOURCE.get(resolved)
        if target is None and resolved.startswith(("openapi/", "schemas/")):
            target = resolved
        suffix = ("#" + u.fragment) if u.fragment else ""
        if target:
            href = relative(page,target) + suffix
        elif (ROOT / resolved).exists():
            href = REPO + "/blob/main/" + resolved + suffix
        else:
            raise ValueError(f"Broken documentation link: {source}: {href}")
        return 'href="' + escape(href, quote=True) + '"'
    return re.sub(r'href="([^"]+)"', change, body)

def render(md, source, page):
    engine = markdown.Markdown(extensions=["fenced_code","tables","toc"])
    html = engine.convert(md)
    return fix_links(html,source,page), engine.toc_tokens

def toc_list(tokens):
    return "".join(f'<a href="#{escape(t["id"],quote=True)}">{escape(t["name"])}</a>' + toc_list(t["children"]) for t in tokens if t["level"] <= 3)

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)

def layout(page, body, toc):
    title,_,group = PAGES[page]
    root = relative(page,"index.html").removesuffix("index.html")
    nav = ""
    for label, entries in GROUPS.items():
        nav += f"<h2>{escape(label)}</h2>"
        for dest,name,_ in entries:
            active = ' aria-current="page"' if dest == page else ""
            nav += f'<a href="{relative(page,dest)}"{active}>{escape(name)}</a>'
    return f"""<!doctype html>
<html lang="en" data-root="{root}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="PrymeStudy Connect developer documentation — {escape(title)}">
<title>{escape(title)} | PrymeStudy Connect Docs</title>
<link rel="stylesheet" href="{root}style.css"><script defer src="{root}app.js"></script></head>
<body><header><div class="top"><button class="mobile" aria-label="Toggle navigation" aria-expanded="false">Menu</button>
<a class="brand" href="{root}index.html">PrymeStudy <span>Connect</span></a>
<div class="search"><input id="search" type="search" aria-label="Search documentation" placeholder="Search documentation"><div id="results" class="results" aria-live="polite"></div></div>
<nav class="topnav" aria-label="External links"><a href="https://prymestudy.com">PrymeStudy</a><a href="{REPO}">GitHub ↗</a></nav></div></header>
<div class="layout"><nav class="sidebar" aria-label="Documentation navigation">{nav}</nav>
<main id="content"><div class="crumb">Connect / {escape(group)} / {escape(title)} · v1</div>{body}
<footer class="footer">PrymeStudy Connect · Public integration contract · <a href="{REPO}">View source on GitHub</a> · <a href="{root}openapi/connect-v1.yaml">OpenAPI</a></footer></main>
<aside class="toc"><strong>On this page</strong>{toc_list(toc)}</aside></div></body></html>"""

def overview():
    links = [
        ("docs/GETTING_STARTED.html","Get started","Configure an integration and register a signing key."),
        ("docs/INTEGRATION_WALKTHROUGH.html","Connect your student portal","Integrate an existing portal without replacing it."),
        ("docs/SIS_AND_LMS.html","Sync academic data","Students, courses, enrollments and job status."),
        ("docs/SSO.html","Single sign-on","Secure one-time identity handoffs."),
        ("api/index.html","API reference","All public v1 operations, request fields and responses."),
        ("docs/PARTNER_CERTIFICATION.html","Prepare for production","Sandbox certification and approval gates."),
    ]
    cards = "".join(f'<a href="{p}">{escape(t)}<small>{escape(d)}</small></a>' for p,t,d in links)
    return f"""<section class="hero"><div class="eyebrow">Developer documentation</div>
<h1>Connect your institution to PrymeStudy.</h1>
<p>Keep your existing student portal, SIS or LMS. Integrate approved PrymeStudy capabilities through one secure, versioned interface.</p>
<a class="primary" href="docs/GETTING_STARTED.html">Start integrating</a><a href="api/index.html">Explore API reference →</a></section>
<h2 id="integration-paths">Choose your integration path</h2><div class="link-grid">{cards}</div>
<h2 id="architecture">One integration. Two authorities.</h2><pre><code>Partner backend
  → auth.prymestudy.com    (machine identity)
  → prymestudy.com/connect/v1    (platform API)
  → approved academic workflows</code></pre>
<p>Start in sandbox, use stable source identifiers and request only the scopes your institution approves. The partner keeps its existing system; PrymeStudy enforces its own academic, identity and access rules.</p>
<h2 id="sdks">Choose your SDK</h2><div class="link-grid">
<a href="sdk/php/README.html">PHP / Laravel<small>PHP 8.2+</small></a>
<a href="sdk/typescript/README.html">TypeScript / Node.js<small>Node.js 20+</small></a>
<a href="sdk/python/README.html">Python<small>Python 3.11+</small></a>
<a href="examples/raw-http/README.html">Raw HTTPS<small>Any trusted backend</small></a></div>
<h2 id="availability">Availability</h2><p>This portal describes the public v1 contract, not a guarantee that every PrymeStudy module or external LMS connector is available. Production access requires a matching deployed server, approved scopes and partner certification. SDK source is public; registry publication is a separate release step.</p>"""

def api_reference():
    spec = yaml.safe_load((ROOT / "openapi/connect-v1.yaml").read_text())
    scopes = {"createConnectLaunch":"connect:sso.launch","upsertConnectStudents":"students:write","upsertConnectCourses":"courses:write","upsertConnectEnrollments":"enrollments:write","getConnectSyncJob":"sync:read"}
    def schema_link(s):
        if "$ref" in s:
            name = s["$ref"].split("/")[-1]
            return f'<a href="#schema-{escape(name)}">{escape(name)}</a>'
        if s.get("type") == "array":
            return "array of " + schema_link(s.get("items",{}))
        t=s.get("type","any")
        return escape(" / ".join(t) if isinstance(t,list) else str(t))
    def fields(s):
        if s.get("type")=="array":
            return fields(s.get("items",{}))
        props=s.get("properties",{})
        if not props:
            return ""
        out='<table><thead><tr><th>Field</th><th>Type</th><th>Required</th><th>Constraints</th></tr></thead><tbody>'
        for name,p in props.items():
            constraints = {k:v for k,v in p.items() if k in ("minLength","maxLength","minItems","maxItems","minimum","maximum","enum","const","format")}
            out+=f'<tr><td><code>{escape(name)}</code></td><td>{schema_link(p)}</td><td>{"Yes" if name in s.get("required",[]) else "No"}</td><td>{escape(json.dumps(constraints,ensure_ascii=False)) if constraints else "—"}</td></tr>'
            nested = p.get("items",{}) if p.get("type")=="array" else p
            if nested.get("properties"):
                out+=f'<tr><td colspan="4">{fields(nested)}</td></tr>'
        return out+"</tbody></table>"
    body='<h1>API reference</h1><p>Generated from the public OpenAPI 3.1 contract. Requests are server-side only. <a href="../openapi/connect-v1.yaml">Download OpenAPI YAML</a>.</p>'
    toc=[]
    for path,ops in spec["paths"].items():
        for method,op in ops.items():
            if method not in ("get","post","put","patch","delete"):continue
            id=op["operationId"]
            title=op["summary"]
            toc.append({"id":id,"name":method.upper()+" "+path,"level":2,"children":[]})
            host=op.get("servers",spec["servers"])[0]["url"]
            body+=f'<section><h2 id="{id}">{escape(title)}</h2><p class="method">{method.upper()}</p><pre><code>{escape(host+path)}</code></pre>'
            body+=f'<p><strong>Authorization:</strong> {escape(scopes.get(id,"ES256 client assertion; no bearer token required"))}</p>'
            if op.get("parameters"):
                body+='<h3>Parameters</h3><ul>'
                for param in op["parameters"]:
                    if "$ref" in param:param=spec["components"]["parameters"][param["$ref"].split("/")[-1]]
                    body+=f'<li><code>{escape(param["name"])}</code> — {escape(param["in"])}; {"required" if param.get("required") else "optional"}. {escape(param.get("description",""))}</li>'
                body+="</ul>"
            if "requestBody" in op:
                for media,definition in op["requestBody"]["content"].items():
                    s=definition["schema"]
                    body+=f'<h3>Request body</h3><p><code>{escape(media)}</code> · {schema_link(s)}</p>'+fields(s)
            body+="<h3>Responses</h3><table><thead><tr><th>Status</th><th>Meaning</th><th>Schema</th></tr></thead><tbody>"
            for status,response in op["responses"].items():
                if "$ref" in response: response=spec["components"]["responses"][response["$ref"].split("/")[-1]]
                s=response.get("content",{}).get("application/json",{}).get("schema",{})
                body+=f'<tr><td>{escape(str(status))}</td><td>{escape(response.get("description",""))}</td><td>{schema_link(s)}</td></tr>'
            body+="</tbody></table></section>"
    body+='<h2 id="schemas">Schemas</h2>'
    toc.append({"id":"schemas","name":"Schemas","level":2,"children":[]})
    for name,s in spec["components"]["schemas"].items():
        body+=f'<h3 id="schema-{escape(name)}">{escape(name)}</h3>'+fields(s)
    return body,toc

def build():
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for asset in ("style.css","app.js"):
        shutil.copy2(ROOT/"site"/asset,OUT/asset)
    for folder in ("openapi","schemas"):
        shutil.copytree(ROOT/folder,OUT/folder)
    search=[]
    for page,(title,source,group) in PAGES.items():
        if page=="index.html":
            body=overview()
            toc=[{"id":x,"name":y,"level":2,"children":[]} for x,y in [("integration-paths","Integration paths"),("architecture","Architecture"),("sdks","SDKs"),("availability","Availability")]]
        elif page=="api/index.html":body,toc=api_reference()
        else:body,toc=render((ROOT/source).read_text(encoding="utf-8"),source,page)
        dest=OUT/page
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(layout(page,body,toc),encoding="utf-8")
        parser=PlainText();parser.feed(body)
        search.append({"path":page,"title":title,"group":group,"text":" ".join(parser.parts)})
    (OUT/"search.json").write_text(json.dumps(search,ensure_ascii=False),encoding="utf-8")
    (OUT/".nojekyll").touch()
    print(f"Built {len(PAGES)} documentation pages in {OUT}")
if __name__=="__main__":build()
