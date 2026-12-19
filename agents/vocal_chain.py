"""pofi-vocal-chain - compact Agentverse Hosted. No API keys. English only.
Test: style=singer, genre=pop, problem=harsh sibilance vocal buried, microphone=condenser
By Cyclone / DJ LOPZY."""
import json,re,unicodedata
from datetime import datetime,timezone
from uuid import uuid4
from uagents import Agent,Context,Field,Model,Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement,ChatMessage,TextContent,chat_protocol_spec
def _norm(s):
    s=unicodedata.normalize("NFKD",str(s).lower()); return "".join(c for c in s if not unicodedata.combining(c)).strip()
def kv(t): return {k.strip().lower():v.strip() for k,v in re.findall(r"(\w+)\s*=\s*([^,;\n]+)",t)}

# ---------- Vocal Chain ----------
class VocalRequest(Model):
    style: str = Field(default="singer", description="singer, rapper, host, streamer")
    genre: str = Field(default="pop")
    problem: str = Field(default="harsh sibilance, vocal buried")
    microphone: str = Field(default="condenser")


class VocalResponse(Model):
    chain: list[str]
    settings: list[str]
    recording_tips: list[str]
    note: str

# --------------------------------------------------------------- Vocal Chain
def vocal_chain(req: VocalRequest) -> VocalResponse:
    style = _norm(req.style)
    rap = any(w in style for w in ("rap", "hip", "trap"))
    host = any(w in style for w in ("host", "stream", "podcast", "radio"))
    chain = [
        "1. Gain/clip gain: peaks -12 to -6 dBFS, average near -18 dBFS; fix level before plugins",
        "2. Cleanup EQ: high-pass 70-90 Hz (singer) / 60-80 Hz (rapper) / 80-100 Hz (host), 18 dB/oct",
        "3. Subtractive EQ: cut boxiness 300-500 Hz by 2-3 dB Q1; cut nasal 800 Hz-1 kHz by 1-2 dB if needed",
        "4. De-esser: 5-8 kHz band, threshold for 3-6 dB reduction only on S/T sounds",
        "5. Compressor 1 (leveling): 3:1, attack 5-10 ms, release 80-120 ms, 3-5 dB gain reduction",
        "6. Compressor 2 (character, optional): 2:1, attack 20-30 ms, release 150-250 ms, 1-3 dB reduction",
        "7. Presence EQ: gentle shelf +1.5 to +3 dB at 10-12 kHz after de-essing, never before",
        "8. Saturation: 5-15% drive / -20 to -14 dB blend for density without fizz",
    ]
    if rap:
        chain += ["9. Ad-lib bus: high-pass 300 Hz, low-pass 8 kHz, delay 1/8 dotted, feedback 20-30%, tucked -8 to -12 dB under lead",
                  "10. Lead delay throw: 1/4 note, feedback 25%, high-pass delay return 300 Hz, automate only phrase endings"]
    elif host:
        chain += ["9. Broadcast density: limiter ceiling -3 dBFS for voice bus, 1-2 dB reduction on peaks",
                  "10. Room control: expander/gate threshold just below speech, attack 1 ms, release 150-250 ms"]
    else:
        chain += ["9. Reverb send: plate/hall 1.6-2.4 s decay, pre-delay 30-60 ms, high-pass return 250 Hz, low-pass return 6-8 kHz",
                  "10. Delay send: 1/8 or dotted 1/8, feedback 20-35%, sidechain delay from lead vocal 2-4 dB"]
    tips = [f"Mic ({req.microphone}): 15-20 cm distance, slightly off-axis, pop filter 5-8 cm from capsule",
            "Record dry at 24-bit/48 kHz; print effects later, keep a clean take",
            "Comp the best phrases first, tune timing before tuning pitch"]
    if "harsh" in _norm(req.problem) or "sibil" in _norm(req.problem):
        tips.append("Harsh S: move mic 2-3 cm off-axis and lower de-esser threshold before cutting all treble")
    if "buried" in _norm(req.problem):
        tips.append("Buried vocal: cut music 2-4 kHz by 2 dB and automate vocal phrases +1.5 dB")
    return VocalResponse(chain=chain,
        settings=[f"Style: {req.style} | Genre: {req.genre}",
                  "Target vocal bus peak: -6 to -3 dBFS before mix bus",
                  "Reverb/delay on sends, not inserts, so dry vocal stays upfront"],
        recording_tips=tips,
        note="Audition-style vocal chain plan with exact starting values; it does not process your recording.")

def desde_texto(texto):
    texto=(texto or "").strip(); k=kv(texto)
    req=VocalRequest(**json.loads(texto)) if texto.startswith("{") else VocalRequest(style=k.get("style","singer"),genre=k.get("genre","pop"),problem=k.get("problem",k.get("problems","harsh sibilance, vocal buried")),microphone=k.get("microphone",k.get("mic","condenser")))
    r=vocal_chain(req)
    return "Vocal Chain\n"+"\n".join(r.chain)+"\n\nSettings:\n"+"\n".join("• "+x for x in r.settings)+"\n\nRecording tips:\n"+"\n".join("• "+x for x in r.recording_tips)+"\n\n"+r.note
NAME="pofi-vocal-chain"; EXAMPLE="style=singer, genre=pop, problem=harsh sibilance vocal buried, microphone=condenser"; REQ=VocalRequest; RESP=VocalResponse; HANDLER=vocal_chain
agent=Agent(name=NAME,description="Audition-style vocal chain assistant for singers, rappers and hosts: gain, de-ess, EQ, compression, reverb/delay with exact values. Gives a plan, does not process audio. Deterministic, no API keys. By Cyclone / DJ LOPZY.",metadata={"keywords":["vocal chain","singer","rapper","de-esser","reverb","delay","adobe audition alternative","pofi"]})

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
