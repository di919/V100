import streamlit as st
from groq import Groq
import datetime, json, urllib.parse, random

st.set_page_config(page_title="Leo's KI v10002", page_icon="🧠", layout="wide")
client = Groq(api_key=st.secrets["GROQ_API_KEY"])
MODEL = "openai/gpt-oss-20b"

st.markdown("<style>.stApp{background:linear-gradient(180deg,#0e1117,#111827);} h1{text-align:center;}</style>", unsafe_allow_html=True)

if "messages" not in st.session_state: st.session_state.messages=[]
if "memory" not in st.session_state: st.session_state.memory=""

with st.sidebar:
    st.title("🧠 Leo's KI")
    st.caption("v10002 - Final Boss")
    modus = st.selectbox("Modus", ["🤖 Normal wie Meta AI","🎨 Bilder Maler","💻 Profi Coder","🧮 Mathe Genie","🌍 Übersetzer","📖 Story Schreiber","🎮 Gamer Freund","😂 Lustig","🏫 Hausaufgaben Helfer","❓ Quiz Master","🔥 Roast Modus"])
    stil = st.selectbox("Bild-Stil", ["Realistisch","Anime","Cartoon","3D Pixar","Minecraft","GTA Style","Cyberpunk"])
    kreativ = st.slider("Kreativität",0.0,1.5,0.7,0.1)
    st.divider()
    st.write("**🧠 Gedächtnis:**")
    st.info(st.session_state.memory or "Noch leer. Erzähl Leo was über dich!")
    if st.button("🗑️ Alles löschen"):
        st.session_state.messages=[]; st.session_state.memory=""; st.rerun()
    if st.session_state.messages:
        st.download_button("⬇️ Chat speichern", json.dumps(st.session_state.messages,ensure_ascii=False,indent=2), "leo_chat.json")

st.title("🧠 Leo's KI v10002")
st.caption("Ich beantworte alles, merke mir dich, kann coden UND Bilder erstellen 🎨")

def male_bild(beschreibung):
    stile = {"Realistisch":"ultra realistic, 4k photo","Anime":"anime style","Cartoon":"cartoon style","3D Pixar":"3d pixar render","Minecraft":"minecraft style","GTA Style":"GTA V game style","Cyberpunk":"cyberpunk neon"}
    prompt_en = f"{beschreibung}, {stile[stil]}, high quality, detailed"
    return f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt_en)}?width=1024&height=1024&seed={random.randint(1,999999)}&model=flux"

basis = f"""Du bist Leo's KI v10002, erschaffen von Leo, so gut wie Meta AI.
Heute: {datetime.date.today()}. Gedächtnis über User: {st.session_state.memory}
Du beantwortest JEDE Frage, merkst dir den User, kannst Profi coden (Python, HTML, JS, Lua), Mathe Schritt für Schritt, Schule, Gaming.
Beim Coden immer kompletter Code + Erklärung. Antworte auf Deutsch, freundlich mit Emojis.
Aktueller Modus: {modus}"""

for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="🧠" if m["role"]=="assistant" else "😎"):
        st.markdown(m["content"])
        if m.get("image"): st.image(m["image"])

cols = st.columns(4)
for i,v in enumerate(["🎨 Erstelle einen Drachen","💻 Code mir ein Spiel","❓ Mach ein Quiz","📖 Schreib eine Story"]):
    if cols[i].button(v): st.session_state.quick=v

prompt = st.chat_input("Frag Leo was oder sag: Erstelle ein Bild von...")
if "quick" in st.session_state: prompt = st.session_state.pop("quick")

if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user", avatar="😎"): st.markdown(prompt)

    try:
        r = client.chat.completions.create(model=MODEL, temperature=0, messages=[{"role":"user","content":f"Neue Fakten über User aus '{prompt}'? Altes Gedächtnis: {st.session_state.memory}. Nur neue Fakten als Liste oder '-'"}])
        neu=r.choices[0].message.content.strip()
        if neu!="-" and neu not in st.session_state.memory: st.session_state.memory+="\n"+neu
    except: pass

    woerter = ["male","mal ","bild","zeichne","erstelle","erstell","generiere","mach ein bild","mach mir ein","foto von","🎨"]
    will_bild = modus=="🎨 Bilder Maler" or any(w in prompt.lower() for w in woerter) and not any(w in prompt.lower() for w in ["code","programm","spiel in python","website","text","story","geschichte"])

    with st.chat_message("assistant", avatar="🧠"):
        if will_bild:
            with st.spinner("Leo erstellt dein Bild... 🎨"):
                try:
                    r=client.chat.completions.create(model=MODEL,temperature=0.7,messages=[{"role":"user","content":f"Übersetze diese Bildidee in einen kurzen englischen Bild-Prompt, nur der Prompt: {prompt}"}])
                    bild_prompt=r.choices[0].message.content.strip()
                except: bild_prompt=prompt
                url=male_bild(bild_prompt)
                st.markdown(f"Hier ist dein Bild im **{stil}** Stil! 🎨")
                st.image(url)
                st.caption(bild_prompt)
                st.session_state.messages.append({"role":"assistant","content":f"Hier ist dein Bild! 🎨 {prompt}","image":url})
        else:
            stream=client.chat.completions.create(model=MODEL,temperature=kreativ,stream=True,
                messages=[{"role":"system","content":basis}]+[{"role":m["role"],"content":m["content"]} for m in st.session_state.messages[-20:]])
            antwort=st.write_stream(c.choices[0].delta.content or "" for c in stream)
            st.session_state.messages.append({"role":"assistant","content":antwort})
    st.rerun()
