# -*- coding: utf-8 -*-
"""Gera o blog do Não Perca Venda a partir de ferramentas/posts.json.

Uso:  python3 ferramentas/gerar_blog.py ferramentas/posts.json site

- Posts com "corpo_html" viram site/blog/<slug>.html (página completa).
- Posts com "estatico": true já existem em site/blog/ e não são regerados.
- Sempre regera: site/blog/index.html, site/sitemap.xml e a seção "## Blog" de site/llms.txt.
"""
import json, os, sys, html, re

BASE = "https://www.naopercavenda.com.br"
OG = BASE + "/img/og-naopercavenda.jpg"
e = html.escape

CSS = """
:root{--bg:#F3F7F2;--card:#fff;--ink:#13211A;--mut:#55645C;--line:#DCE5DB;--green:#1B7A55;--soft:#DDF0E4;--amber:#EBA92A;--amber-soft:#FCEFD2;--peach:#F7D9C6;--mint:#BFE6CF;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#0E1713;--card:#16231C;--ink:#E7EFE9;--mut:#9DB0A5;--line:#273A2F;--green:#3DBE87;--soft:#163325;--amber:#F2BC4B;--amber-soft:#3A2E12;--peach:#4A3326;--mint:#1F4A35;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.7 Figtree,system-ui,sans-serif}
a{color:var(--green)}
.nav{border-bottom:1px solid var(--line);background:var(--bg)}
.nav div,.art,footer div{max-width:760px;margin:0 auto;padding:0 20px}
.wide .nav div,.wide .art,.wide footer div{max-width:1040px}
.nav div{display:flex;justify-content:space-between;align-items:center;gap:12px;min-height:60px}
.nav a.logo{font-weight:800;text-decoration:none;color:var(--ink)}
.nav nav{display:flex;gap:18px;align-items:center}
.nav nav a:not(.btn){color:var(--mut);text-decoration:none;font-weight:600;font-size:15px}
.btn{display:inline-block;background:var(--green);color:#fff;font-weight:700;text-decoration:none;padding:12px 20px;border-radius:999px}
@media (prefers-color-scheme:dark){.btn{color:#08130E}}
.crumb{font-size:14px;color:var(--mut);margin:28px 0 8px}
h1{font-size:clamp(2rem,5vw,2.8rem);line-height:1.1;margin:0 0 16px;letter-spacing:-.02em;text-wrap:balance}
h2{font-size:1.6rem;line-height:1.2;margin:48px 0 12px;letter-spacing:-.01em}
h3{font-size:1.2rem;margin:28px 0 8px}
.lead{font-size:1.15rem;color:var(--mut)}
.tag{display:inline-block;font-size:13px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;background:var(--amber-soft);color:var(--ink);border-radius:999px;padding:4px 12px;margin-bottom:12px}
.meta{font-size:14px;color:var(--mut);margin:-6px 0 18px}
.aviso{border-left:4px solid var(--amber);background:var(--card);border-radius:0 12px 12px 0;padding:12px 16px;font-size:15px;color:var(--mut);margin:20px 0}
.box{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px 22px;margin:20px 0}
.chat{background:var(--soft);border-radius:18px;padding:16px;margin:16px 0;display:grid;gap:8px}
.m{max-width:86%;padding:10px 14px;border-radius:14px;font-size:16px;line-height:1.5}
.m.out{justify-self:end;background:var(--card);border-bottom-right-radius:4px}
.m.in{justify-self:start;background:var(--mint);border-bottom-left-radius:4px}
.msg{background:var(--soft);border-radius:14px 14px 14px 4px;padding:14px 16px;margin:12px 0;font-size:17px}
table{width:100%;border-collapse:collapse;font-size:16px;background:var(--card);border-radius:12px;overflow:hidden}
th,td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left}
th{background:var(--soft)}
.scroll{overflow-x:auto}
.pill{display:inline-block;white-space:nowrap;font-size:12px;font-weight:700;border-radius:999px;padding:2px 10px;background:var(--soft);color:var(--green)}
.nota{font-size:14px;color:var(--mut)}
.cta{background:var(--amber-soft);border-radius:20px;padding:26px;margin:48px 0}
.cta h2{margin-top:0}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin:20px 0}
@media (max-width:700px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden;text-decoration:none;color:var(--ink);display:grid;align-content:start}
.card:hover{border-color:var(--green)}
.card .top{height:110px;display:flex;align-items:center;justify-content:center;font-size:48px}
.card .tx{padding:18px 20px 22px;display:grid;gap:6px}
.card h3{margin:0;font-size:1.15rem;line-height:1.3}
.card p{margin:0;color:var(--mut);font-size:15px;line-height:1.5}
.card .res{font-weight:800;color:var(--green);font-size:15px}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:0 18px;margin:10px 0}
summary{cursor:pointer;font-weight:700;padding:14px 0}
details p{margin-top:0}
footer{border-top:1px solid var(--line);margin-top:56px;padding:28px 0;font-size:14px;color:var(--mut)}
footer ol{padding-left:18px}
"""

FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700;800&display=swap">"""

NAV = """<header class="nav"><div>
  <a class="logo" href="../">Não Perca Venda</a>
  <nav><a href="index.html">Blog</a><a class="btn" href="../#demo">Demonstração</a></nav>
</div></header>"""

PARA = """<p><b>Para quem é:</b> <a href="../para/clinicas-de-estetica.html">Clínicas de estética</a> · <a href="../para/consultorios.html">Consultórios</a> · <a href="../para/saloes-e-barbearias.html">Salões e barbearias</a> · <a href="../para/pet-shops.html">Pet shops</a> · <a href="../para/lojas-de-produtos.html">Lojas de produtos</a></p>"""

FOOT = f"""<footer><div>
{PARA}
<p>© 2026 Não Perca Venda · <a href="../">naopercavenda.com.br</a> · <a href="index.html">Blog</a></p>
</div></footer>"""

CTA = """<section class="cta"><h2>Quer a lista de quem chamar hoje pronta todo dia?</h2><p>O Não Perca Venda conecta sua planilha ou seu sistema, usa o prazo de retorno que você define para cada item e mostra quem chamar hoje, com a mensagem pronta para o WhatsApp.</p><p><a class="btn" href="../#demo">Quero uma demonstração</a> &nbsp; <a href="../#calculadora">Calcular quanto estou perdendo</a></p></section>"""

FIXAS = ["", "tutorial/", "para/clinicas-de-estetica.html", "para/consultorios.html",
         "para/saloes-e-barbearias.html", "para/pet-shops.html", "para/lojas-de-produtos.html", "blog/"]

MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
def data_br(d):
    a, m, dd = d.split("-"); return f"{int(dd)} de {MESES[int(m)-1]} de {a}"

def head(title, desc, url, og_type, schema, og_title):
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Não Perca Venda">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{OG}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
{FONTS}
<script type="application/ld+json">
{json.dumps(schema, ensure_ascii=False, indent=1)}
</script>
<style>{CSS}</style>
</head>"""

def pagina_post(p, todos):
    url = f"{BASE}/blog/{p['slug']}.html"
    graph = [
      {"@type":"BlogPosting","headline":p["titulo"],"description":p["descricao"],"inLanguage":"pt-BR",
       "datePublished":p["data"],"dateModified":p.get("atualizado",p["data"]),"mainEntityOfPage":url,
       "image":OG,"keywords":", ".join(p.get("palavras_chave",[])),
       "author":{"@type":"Organization","name":"Não Perca Venda","url":BASE+"/"},
       "publisher":{"@type":"Organization","name":"Não Perca Venda","url":BASE+"/"},
       "isPartOf":{"@type":"Blog","name":"Blog Não Perca Venda","url":BASE+"/blog/"}},
      {"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Início","item":BASE+"/"},
        {"@type":"ListItem","position":2,"name":"Blog","item":BASE+"/blog/"},
        {"@type":"ListItem","position":3,"name":p["h1"],"item":url}]}]
    if p.get("faq"):
        graph.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":f["p"],"acceptedAnswer":{"@type":"Answer","text":f["r"]}} for f in p["faq"]]})
    out = [head(p["titulo"]+" | Não Perca Venda", p["descricao"], url, "article", {"@context":"https://schema.org","@graph":graph}, p["h1"])]
    rot = {"caso":"Caso simulado","guia":"Guia"}.get(p["tipo"], "Dicas")
    out.append(f"<body>\n{NAV}\n<main class=\"art\">\n<p class=\"crumb\"><a href=\"../\">Início</a> › <a href=\"index.html\">Blog</a> › {rot}</p>\n<article>")
    out.append(f'<span class="tag">{e(rot)}{(" · "+e(p["segmento"])) if p.get("segmento") else ""}</span>')
    out.append(f'<h1>{e(p["h1"])}</h1>\n<p class="meta">{data_br(p["data"])} · {p.get("leitura_min",5)} min de leitura</p>')
    if p["tipo"] == "caso":
        out.append('<p class="aviso"><b>Este é um caso simulado.</b> A empresa, as pessoas e os números são fictícios. Montamos o exemplo para mostrar como o Não Perca Venda funciona num negócio como este.</p>')
    out.append(p["corpo_html"])
    out.append(CTA)
    if p.get("faq"):
        out.append("<h2>Perguntas frequentes</h2>" + "".join(f"<details><summary>{e(f['p'])}</summary><p>{e(f['r'])}</p></details>" for f in p["faq"]))
    rel = [o for o in sorted(todos, key=lambda x: x["data"], reverse=True) if o["slug"] != p["slug"]][:4]
    out.append("<h2>Leia também</h2><ul>" + "".join(f'<li><a href="{o["slug"]}.html">{e(o["h1"])}</a></li>' for o in rel) + "</ul>")
    out.append(f"</article>\n</main>\n{FOOT}\n</body>\n</html>\n")
    return "\n".join(out)

def card(p):
    rot = {"caso":"Caso simulado","guia":"Guia"}.get(p["tipo"], "Dicas")
    pill = rot + ((" · " + p["segmento"]) if p.get("segmento") else "")
    res = f'<span class="res">{e(p["destaque"])}</span>' if p.get("destaque") else ""
    return (f'<a class="card" href="{p["slug"]}.html"><div class="top" style="background:{p.get("cor","var(--soft)")}" aria-hidden="true">{p.get("emoji","📘")}</div>'
            f'<div class="tx"><span class="pill">{e(pill)}</span><h3>{e(p["h1"])}</h3><p>{e(p["resumo"])}</p>{res}</div></a>')

def indice(posts):
    url = BASE + "/blog/"
    orden = sorted(posts, key=lambda x: (x["data"], x.get("ordem", 0)), reverse=True)
    schema = {"@context":"https://schema.org","@graph":[
      {"@type":"Blog","name":"Blog Não Perca Venda","url":url,"inLanguage":"pt-BR",
       "description":"Guias, dicas e casos simulados sobre recompra pelo WhatsApp para negócios de serviço e produto.",
       "publisher":{"@type":"Organization","name":"Não Perca Venda","url":BASE+"/"}},
      {"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":f"{BASE}/blog/{p['slug']}.html","name":p["h1"]} for i,p in enumerate(orden)]},
      {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Início","item":BASE+"/"},{"@type":"ListItem","position":2,"name":"Blog","item":url}]}]}
    out = [head("Blog Não Perca Venda: guias e casos de recompra pelo WhatsApp",
                "Guias práticos, dicas e casos simulados para fazer o cliente voltar a comprar com lembretes no WhatsApp: estética, consultórios, salões, pet shops e lojas.",
                url, "website", schema, "Blog Não Perca Venda")]
    out.append(f'<body class="wide">\n{NAV}\n<main class="art">\n<p class="crumb"><a href="../">Início</a> › Blog</p>')
    out.append('<h1>Blog Não Perca Venda</h1><p class="lead">Guias práticos e exemplos de como um lembrete no WhatsApp, na hora certa, traz o cliente de volta.</p>')
    guias = [p for p in orden if p["tipo"] != "caso"]; casos = [p for p in orden if p["tipo"] == "caso"]
    if guias:
        out.append('<h2>Guias e dicas</h2><div class="grid">' + "".join(card(p) for p in guias) + "</div>")
    if casos:
        out.append('<h2>Casos simulados</h2><p class="nota">Empresas e números fictícios, montados para mostrar o app funcionando em negócios diferentes. A conta de cada caso está aberta no texto.</p><div class="grid">' + "".join(card(p) for p in casos) + "</div>")
    out.append('<section class="cta"><h2>Seu negócio vive de cliente que volta?</h2><p>Mostramos o painel com um exemplo do seu negócio, de graça.</p><p><a class="btn" href="../#demo">Quero uma demonstração</a></p></section>')
    out.append(f"</main>\n{FOOT}\n</body>\n</html>\n")
    return "\n".join(out)

def sitemap(posts, hoje):
    urls = [(u, hoje) for u in FIXAS] + [(f"blog/{p['slug']}.html", p.get("atualizado", p["data"])) for p in sorted(posts, key=lambda x: x["data"], reverse=True)]
    linhas = "".join(f"  <url>\n    <loc>{BASE}/{u}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n" for u, d in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{linhas}</urlset>\n'

def llms(txt, posts):
    itens = "\n".join(f"- [{('Caso simulado: ' if p['tipo']=='caso' else '')}{p['h1']}]({BASE}/blog/{p['slug']}.html): {p['resumo']}" for p in sorted(posts, key=lambda x: x["data"], reverse=True))
    bloco = f"## Blog\nGuias, dicas e casos simulados (casos com empresas e números fictícios, para ilustrar o uso):\n- [Blog]({BASE}/blog/)\n{itens}\n\n"
    if "## Blog" in txt:
        return re.sub(r"## Blog\n.*?(?=\n## |\Z)", bloco.rstrip("\n") + "\n", txt, flags=re.S)
    return txt.replace("## Contato", bloco + "## Contato")

if __name__ == "__main__":
    pj, site = sys.argv[1], sys.argv[2]
    posts = json.load(open(pj, encoding="utf-8"))
    slugs = [p["slug"] for p in posts]
    assert len(slugs) == len(set(slugs)), "slug repetido em posts.json"
    for p in posts:
        if p.get("estatico"):
            # Posts antigos subidos à mão ficam só no servidor; se não estiverem no repositório, apenas avisa.
            if not os.path.exists(os.path.join(site, "blog", p["slug"] + ".html")):
                print("aviso: " + p["slug"] + ".html não está no repositório (fica a versão do servidor)")
            continue
        assert p.get("corpo_html"), "post sem corpo_html: " + p["slug"]
        open(os.path.join(site, "blog", p["slug"] + ".html"), "w", encoding="utf-8").write(pagina_post(p, posts))
    open(os.path.join(site, "blog", "index.html"), "w", encoding="utf-8").write(indice(posts))
    hoje = max(p.get("atualizado", p["data"]) for p in posts)
    open(os.path.join(site, "sitemap.xml"), "w", encoding="utf-8").write(sitemap(posts, hoje))
    lp = os.path.join(site, "llms.txt")
    atual = open(lp, encoding="utf-8").read()
    novo = llms(atual, posts)
    assert len(novo) > 200, "llms.txt ficou vazio"
    open(lp, "w", encoding="utf-8").write(novo)
    print("ok:", len(posts), "posts;", sum(1 for p in posts if not p.get("estatico")), "gerados")
