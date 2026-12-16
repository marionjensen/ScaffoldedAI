"""Build index.html for the context engineering lesson from source.md.

Run from anywhere:  python3 lessons/context-engineering/build.py

source.md is the single source of truth for the lesson text. Each "## N. Title"
heading starts a topic. Everything above the first topic is the introduction.
Only the Markdown this lesson uses is supported: paragraphs, "- " bullets,
"> " quotes, [links](https://...), **bold** and *italic*. A block between
"::: Label" and ":::" becomes a collapsed, optional note titled Label.
"""

import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source.md"
OUT = HERE / "index.html"
TUTOR_FILE = "context-engineering-tutor.md"
ARTICLE_URL = "https://www.anthropic.com/research/effective-context-engineering-for-ai-agents"
START_MESSAGE = (
    "Be the tutor described in this file. I've read some or all of the article "
    "\"Effective context engineering for AI agents\" and I'm ready to talk it through. "
    "Please read the article here, so we're working from the same text: " + ARTICLE_URL
)


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(
        r"\[([^\]]+)\]\((https://[^)\s]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        text,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return text


def blocks_to_html(lines):
    out, para, items, quote = [], [], [], []
    aside = None  # [label, lines] while inside a "::: Label" block

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
        if quote:
            out.append("<blockquote><p>" + inline(" ".join(quote)) + "</p></blockquote>")
            quote.clear()

    for raw in lines:
        line = raw.rstrip()
        if aside is not None:
            if line == ":::":
                out.append(
                    f'<details class="aside"><summary>{inline(aside[0])}</summary>'
                    + blocks_to_html(aside[1]) + "</details>"
                )
                aside = None
            else:
                aside[1].append(line)
            continue
        if line.startswith("::: "):
            flush()
            aside = [line[4:].strip(), []]
        elif not line:
            flush()
        elif line.startswith("- "):
            if para or quote:
                flush()
            items.append(line[2:])
        elif line.startswith("> "):
            if para or items:
                flush()
            quote.append(line[2:])
        else:
            if items or quote:
                flush()
            para.append(line)
    flush()
    return "\n".join(out)


def parse(source):
    lines = source.splitlines()
    title = lines[0].lstrip("# ").strip()
    intro, topics, current = [], [], None
    for line in lines[1:]:
        m = re.match(r"^## (\d+)\. (.+)$", line)
        if m:
            current = {"num": int(m.group(1)), "title": m.group(2).strip(), "lines": []}
            topics.append(current)
        elif current is None:
            intro.append(line)
        else:
            current["lines"].append(line)
    return title, intro, topics


def build():
    title, intro, topics = parse(SOURCE.read_text(encoding="utf-8"))
    total = len(topics)
    nav = "".join(
        f'<a href="#topic-{t["num"]}">{t["num"]}. {html.escape(t["title"])}</a>' for t in topics
    )
    sections = []
    for i, t in enumerate(topics):
        last = i == total - 1
        nxt = "Finish and meet your tutor" if last else f"Continue to Topic {topics[i + 1]['num']}"
        sections.append(f"""
<section class="topic" id="topic-{t['num']}" data-i="{i}"{' hidden' if i else ''}>
  <p class="kicker">Topic {t['num']} of {total}</p>
  <h2>{html.escape(t['title'])}</h2>
  {blocks_to_html(t['lines'])}
  <div class="notes">
    <label for="note-{t['num']}">Your notes <span>(optional)</span></label>
    <p class="hint">Say what you learned in your own words, or write down a question you still have. The tutor can use either.</p>
    <textarea id="note-{t['num']}" data-n="{t['num']}" rows="3"></textarea>
  </div>
  <button class="next" type="button" data-i="{i}">{nxt}</button>
</section>""")

    page = TEMPLATE
    for key, val in {
        "{{TITLE}}": html.escape(title),
        "{{INTRO}}": blocks_to_html(intro),
        "{{NAV}}": nav,
        "{{TOPICS}}": "\n".join(sections),
        "{{TOTAL}}": str(total),
        "{{TUTOR_FILE}}": TUTOR_FILE,
        "{{START}}": html.escape(START_MESSAGE),
    }.items():
        page = page.replace(key, val)
    OUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(HERE.parent.parent)} with {total} topics")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="A reading companion to an Anthropic article on context engineering, followed by a conversation with an AI tutor.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#0a0d18);--ink:light-dark(#14161c,#e9ecf5);--soft:light-dark(#4a5060,#aab1c4);--strip:#1240e0;--zone:light-dark(#eef2ff,#141a33);--line:light-dark(#d6ddf5,#26305a)}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
html{scroll-padding-top:24px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Inter,system-ui,sans-serif;overflow-x:clip}
header{background:var(--strip);color:#fff;padding:40px 20px 32px}
.wrap{max-width:720px;margin:0 auto}
h1{font:700 clamp(34px,6vw,52px)/1.05 "Space Grotesk",sans-serif;margin:0 0 12px}
header p{margin:0;font-size:18px;max-width:60ch;opacity:.92}
main{padding:8px 20px 64px}
.intro{border-bottom:1px solid var(--line);padding:24px 0 20px}
.how{background:var(--zone);border-radius:8px;padding:16px 20px;margin:20px 0 0}
.how ol{margin:8px 0 0;padding-inline-start:1.3em}
.controls{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:20px}
.progress{color:var(--soft);font-size:15px}
.linkbtn{display:inline-flex;align-items:center;background:none;border:0;padding:0;color:var(--strip);font:600 16px Inter,sans-serif;text-decoration:underline;cursor:pointer;min-height:44px}
:root:is([data-theme=dark]) .linkbtn{color:#8fa8ff}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) .linkbtn{color:#8fa8ff}}
nav.toc{display:none;flex-direction:column;gap:4px;margin:12px 0 0;padding:12px 16px;border-left:3px solid var(--strip)}
nav.toc.on{display:flex}
nav.toc a{color:inherit}
.topic{padding:36px 0 8px;border-bottom:1px solid var(--line)}
.kicker{margin:0;color:var(--soft);font-size:15px;font-weight:600}
h2{font:700 clamp(26px,4.5vw,34px)/1.15 "Space Grotesk",sans-serif;margin:4px 0 16px}
blockquote{margin:16px 0;padding:4px 18px;border-left:4px solid var(--strip);background:var(--zone);border-radius:0 6px 6px 0}
ul{padding-inline-start:1.3em}li{margin:6px 0}
.notes{background:var(--zone);border-radius:8px;padding:16px 18px;margin:28px 0 20px}
.notes label{font-weight:600}
.notes label span{font-weight:400;color:var(--soft)}
.hint{margin:4px 0 10px;color:var(--soft);font-size:15px}
textarea{width:100%;font:16px/1.5 Inter,sans-serif;padding:10px 12px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);resize:vertical}
button.next,.cta a,.cta button{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 22px;border:0;border-radius:6px;background:var(--strip);color:#fff;font:600 17px Inter,sans-serif;text-decoration:none;cursor:pointer}
button.next{margin:4px 0 28px}
button:focus-visible,a:focus-visible,textarea:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
.handoff{padding:40px 0 0}
.steps{list-style:none;padding:0;margin:20px 0;display:grid;gap:16px}
.steps li{background:var(--zone);border-radius:8px;padding:18px 20px;margin:0}
.steps h3{margin:0 0 6px;font:700 20px/1.2 "Space Grotesk",sans-serif}
.steps p{margin:0 0 12px}
.do{margin:0 0 12px;padding-inline-start:1.3em}.do li{margin:4px 0}
.cta{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.cta .quiet{background:none;color:var(--strip);border:2px solid var(--strip)}
.msg{display:block;overflow-wrap:anywhere;font-size:15px;background:var(--bg);border:1px dashed var(--line);border-radius:6px;padding:10px 12px;margin:0 0 12px}
.done{color:var(--soft);font-size:15px}
.topic a,.intro a{color:var(--strip)}
:root:is([data-theme=dark]) :is(.topic,.intro) a{color:#8fa8ff}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]) :is(.topic,.intro) a{color:#8fa8ff}}
.skim{color:var(--soft);font-size:15px}
details.aside{border:1px solid var(--line);border-radius:8px;padding:0 16px;margin:16px 0}
details.aside summary{cursor:pointer;font-weight:600;min-height:44px;display:flex;align-items:center}
details.aside[open]{padding-bottom:4px}
footer{color:var(--soft);font-size:14px;padding:24px 20px 48px;text-align:center}
@media(prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
</style>
</head>
<body>
<header><div class="wrap">
  <h1>{{TITLE}}</h1>
  <p>A guided reading of one article, then a conversation with an AI tutor.</p>
</div></header>
<main><div class="wrap">
  <div class="intro">
    {{INTRO}}
    <div class="how">
      <strong>How this works</strong>
      <ol>
        <li>Read the article as deeply as you like, with the topics below as your guide.</li>
        <li>Jot notes in the boxes if they help you. They stay in this browser only.</li>
        <li>At the end, download the tutor and talk it through with Claude.</li>
      </ol>
    </div>
    <div class="controls">
      <span class="progress" id="progress" aria-live="polite"></span>
      <button class="linkbtn" id="showall" type="button" aria-expanded="false">Show all topics</button>
      <button class="linkbtn" id="tocbtn" type="button" aria-expanded="false" aria-controls="toc">Jump to a topic</button>
      <a class="linkbtn" href="#handoff" id="skip">Skip to the tutor</a>
    </div>
    <nav class="toc" id="toc" aria-label="Topics">{{NAV}}</nav>
  </div>

  {{TOPICS}}

  <section class="handoff" id="handoff" hidden>
    <p class="kicker">Next step</p>
    <h2>Talk it through with your tutor</h2>
    <p>Reading is the start. The tutor will ask you questions about what you read, send you back to the article when you're stuck, and give you a real situation to work through. It won't lecture. You'll need a Claude account.</p>
    <ol class="steps">
      <li><h3>1. Download the tutor</h3>
        <p>One file. It tells Claude how to be your tutor for this lesson.</p>
        <div class="cta"><a href="{{TUTOR_FILE}}" download>Download the tutor file</a></div></li>
      <li><h3>2. Copy your start message</h3>
        <p>It includes the article's link, so Claude can read the same article you did.</p>
        <code class="msg" id="startmsg">{{START}}</code>
        <div class="cta"><button type="button" id="copystart">Copy start message</button><button type="button" class="quiet" id="copynotes">Copy my notes too</button></div>
        <p class="done" id="copied" aria-live="polite"></p></li>
      <li><h3>3. Open Claude</h3>
        <ul class="do">
          <li><strong>Start</strong> a new chat.</li>
          <li><strong>Attach</strong> the tutor file.</li>
          <li><strong>Paste</strong> the start message.</li>
          <li><strong>Hit send</strong> (or press Enter).</li>
        </ul>
        <p>Keep this page open so you can look back at the topics. When you stop, ask the tutor for a "where you are" note and save it for next time.</p>
        <div class="cta"><a href="https://claude.ai/new" target="_blank" rel="noopener">Open Claude in a new tab</a></div></li>
    </ol>
  </section>
</div></main>
<footer>Part of <a href="https://github.com/marionjensen/ScaffoldedAI">ScaffoldedAI</a>.</footer>
<script>
{
const KEY='context-engineering';
const topics=[...document.querySelectorAll('.topic')];
const handoff=document.getElementById('handoff');
const progress=document.getElementById('progress');
const showall=document.getElementById('showall');
const total={{TOTAL}};
let store={};
try{store=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){store={}}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(store))}catch(e){}};
let shown=Math.min(Math.max(store.shown||1,1),total+1);

function render(){
  topics.forEach((t,i)=>{t.hidden=i>=shown});
  handoff.hidden=shown<=total;
  const all=shown>total;
  progress.textContent=all?'All '+total+' topics open':'Topic '+shown+' of '+total;
  showall.textContent=all?'Show one at a time':'Show all topics';
  showall.setAttribute('aria-expanded',String(all));
  topics.forEach((t,i)=>{t.querySelector('.next').hidden=all&&i<total-1});
}
function open(n){shown=Math.max(shown,n);store.shown=shown;save();render()}

document.querySelectorAll('button.next').forEach(b=>b.addEventListener('click',()=>{
  const i=+b.dataset.i;open(i+2);
  const target=i+1<total?topics[i+1]:handoff;
  target.scrollIntoView();target.querySelector('h2').focus({preventScroll:true});
}));
document.querySelectorAll('.topic h2,.handoff h2').forEach(h=>h.tabIndex=-1);

showall.addEventListener('click',()=>{
  if(shown>total){shown=1;store.shown=1;save();render();window.scrollTo(0,0)}else{open(total+1)}
});
const toc=document.getElementById('toc'),tocbtn=document.getElementById('tocbtn');
tocbtn.addEventListener('click',()=>{const on=toc.classList.toggle('on');tocbtn.setAttribute('aria-expanded',String(on))});
toc.addEventListener('click',e=>{const a=e.target.closest('a');if(!a)return;const n=+a.getAttribute('href').split('-')[1];open(n)});
document.getElementById('skip').addEventListener('click',()=>open(total+1));
if(/^#topic-\\d+$/.test(location.hash))open(+location.hash.split('-')[1]);
if(location.hash==='#handoff')open(total+1);

store.notes=store.notes||{};
document.querySelectorAll('textarea[data-n]').forEach(ta=>{
  ta.value=store.notes[ta.dataset.n]||'';
  ta.addEventListener('input',()=>{store.notes[ta.dataset.n]=ta.value;save()});
});

const copied=document.getElementById('copied');
async function copy(text,label){
  try{await navigator.clipboard.writeText(text);copied.textContent=label+' copied. Paste it into Claude.'}
  catch(e){copied.textContent='Copy did not work here. Select the text and copy it yourself.'}
}
document.getElementById('copystart').addEventListener('click',()=>copy(document.getElementById('startmsg').textContent,'Start message'));
document.getElementById('copynotes').addEventListener('click',()=>{
  const lines=topics.map(t=>{const n=t.id.split('-')[1];const v=(store.notes[n]||'').trim();return v?'Topic '+n+', '+t.querySelector('h2').textContent+': '+v:''}).filter(Boolean);
  const msg=document.getElementById('startmsg').textContent;
  copy(lines.length?msg+'\\n\\nMy notes from the reading:\\n'+lines.join('\\n'):msg,lines.length?'Start message and notes':'Start message (no notes yet)');
});
render();
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    build()
