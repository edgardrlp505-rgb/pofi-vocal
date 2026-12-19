"""pofi-lyric-hook - compact Agentverse Hosted. No API keys. English only.
Test: theme=lemon juice for your ears, style=singer, genre=dubstep, mood=acid, bpm=140
By Cyclone / DJ LOPZY."""

import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec

def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()


class LyricRequest(Model):
    theme: str = Field(default="lemon juice for your ears")
    style: str = Field(default="singer", description="singer, rapper, dj chant or host")
    genre: str = Field(default="dubstep")
    mood: str = Field(default="acid")
    bpm: float = Field(default=140, gt=40, lt=260)
    keywords: str = Field(default="surprise, bass, morning")

class LyricResponse(Model):
    hook_lines: list[str]
    verse_start: list[str]
    structure: list[str]
    rhyme_scheme: str
    performance_tips: list[str]
    note: str

def lyric_hook(req: LyricRequest) -> LyricResponse:
    theme = req.theme.strip().rstrip(".")
    style = _norm(req.style)
    words = [w.strip() for w in req.keywords.split(",") if w.strip()] or ["bass", "light", "night"]
    w1, w2, w3 = (words + words + words)[:3]
    if "rap" in style:
        hook = [f"{theme}, turn the pressure up", f"Whole room jumping when the {w1} hit us",
                f"No small talk, let the {w2} lift us", f"Run it back, run it back, that's the ritual"]
        scheme = "AABB couplets, end rhymes on bars 2 and 4; internal rhyme before each drop"
        tips = ["Record the hook twice: lead centered, shout doubles left/right at -8 dB",
                "Leave the last word before the drop dry and short for impact"]
    elif "dj" in style or "chant" in style or "host" in style:
        hook = [f"Hands up — {theme}!", f"When I say {w1}, you say {w2}!",
                f"One more time, make the whole floor move!", f"Surprise locked, let the bass talk!"]
        scheme = "Call-and-response chant, 4 bars, repeat line 1 as the crowd answer"
        tips = ["Keep each line under 2 seconds at performance tempo", "Never name the surprise artist or track"]
    else:
        hook = [f"{theme}, shining through the night", f"Your heartbeat turns the {w1} into light",
                f"Hold me in the {w2}, don't let go", f"We rise with the {w3}, then we glow"]
        scheme = "ABAB hook: night/light slant rhyme, go/glow perfect rhyme; title in line 1"
        tips = ["Sing line 1 close and intimate, open vowels on lines 3-4",
                "Stack harmony a third above on the title phrase only"]
    bars = "8 bars" if req.bpm >= 130 else "4 bars"
    return LyricResponse(
        hook_lines=hook,
        verse_start=[f"Started with a whisper, now the {w1} is calling",
                     f"Every little heartbeat got the whole room falling",
                     f"Paint it in {req.mood} colors, let the future in",
                     f"This is where the story and the bass begin"],
        structure=[f"Intro tag: 2 bars, title phrase whispered", f"Hook: {bars}, repeat twice",
                   "Verse: 8 bars, story detail, end on a question", f"Pre-drop: 4 bars, shorten lines, raise pitch",
                   "Drop/chorus: hook chant, space for crowd answer", "Outro: title phrase + artist tag"],
        rhyme_scheme=scheme,
        performance_tips=tips + [f"Tempo map: write at {req.bpm:g} BPM; mark breaths every 2 bars",
                                 "Clear samples/interpolations and register splits before release"],
        note="Original short hook and structure plan only; it does not record vocals or guarantee chart performance.")

ALIASES = {"genre": "genero", "city": "ciudad", "minutes": "minutos", "context": "contexto", "energy": "energia"}
def _kv(texto: str) -> dict[str, str]:
    kv = {k.strip().lower(): v.strip() for k, v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)", texto)}
    for en, es in ALIASES.items():
        if en in kv and es not in kv: kv[es] = kv[en]
    return kv
def _json_req(texto: str, modelo): return modelo(**json.loads(texto))

def lyric_desde_texto(texto: str) -> str:
    # compact: logic included above
    # from .logic import lyric_hook
        # from .models import LyricRequest
    if texto.strip().startswith("{"):
        req = _json_req(texto, LyricRequest)
    else:
        kv = _kv(texto)
        req = LyricRequest(theme=kv.get("theme", "lemon juice for your ears"),
                           style=kv.get("style", "singer"), genre=kv.get("genre", "dubstep"),
                           mood=kv.get("mood", kv.get("vibe", "acid")),
                           bpm=float(kv.get("bpm", 140)),
                           keywords=kv.get("keywords", "surprise, bass, morning"))
    r = lyric_hook(req)
    sec = lambda title, items: f"\n{title}:\n" + "\n".join(f"• {x}" for x in items)
    return ("✍️ Lyric Hook" + sec("Hook", r.hook_lines) + sec("Verse start", r.verse_start)
            + sec("Structure", r.structure) + f"\nRhyme scheme: {r.rhyme_scheme}"
            + sec("Performance tips", r.performance_tips) + f"\n\n{r.note}")

desde_texto=lyric_desde_texto
NAME="pofi-lyric-hook"; EXAMPLE="theme=lemon juice for your ears, style=singer, genre=dubstep, mood=acid, bpm=140"; REQ=LyricRequest; RESP=LyricResponse; HANDLER=lyric_hook
agent=Agent(name=NAME,description="Lyric hook writer for singers, rappers, DJs and hosts: original hooks, verse start, structure, rhyme scheme and performance tips. Text only. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":['lyrics','hook','songwriting','singer','rapper','dj chant','pofi']})
chat=Protocol(spec=chat_protocol_spec)
@chat.on_message(ChatMessage)
async def on_chat(ctx:Context,sender:str,msg:ChatMessage):
    await ctx.send(sender,ChatAcknowledgement(timestamp=datetime.now(timezone.utc),acknowledged_msg_id=msg.msg_id))
    try: respuesta=desde_texto(msg.text() or "")
    except Exception as e: respuesta=f"I could not process that ({e}). Try: {EXAMPLE}"
    await ctx.send(sender,ChatMessage(timestamp=datetime.now(timezone.utc),msg_id=uuid4(),content=[TextContent(type="text",text=respuesta)]))
@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx:Context,sender:str,msg:ChatAcknowledgement): pass
agent.include(chat,publish_manifest=True)
structured=Protocol(name=NAME+"-structured",version="1.0.0")
@structured.on_message(REQ,replies={RESP})
async def on_structured(ctx:Context,sender:str,msg): await ctx.send(sender,HANDLER(msg))
agent.include(structured,publish_manifest=True)
if __name__=="__main__": agent.run()
