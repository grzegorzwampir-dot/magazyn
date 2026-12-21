"""
Interfejs użytkownika w Streamlit do zarządzania stanami magazynowymi.
"""
import html
from datetime import datetime

import pandas as pd
import streamlit as st

import magazyn

st.set_page_config(page_title="Zarządzanie Magazynem - Etap 1", page_icon="📦",
                   layout="centered")

OPERACJE = ["Przyjęcie", "Wydanie", "Usunięcie towaru"]

# ---------------------------------------------------------------------------
# Motywy kolorystyczne
# tlo – tło strony, karta – tło kart/formularza, tekst – kolor tekstu,
# akcent – kolor przycisków i wyróżnień
# ---------------------------------------------------------------------------

MOTYWY = {
    "☀️ Jasny": {
        "tlo": "linear-gradient(135deg, #f5f7fa, #dfe9f7, #f5f7fa, #e8eefc)",
        "karta": "rgba(255, 255, 255, 0.85)", "panel": "#ffffff", "tekst": "#1f2937", "akcent": "#4f6bed",
    },
    "🌊 Ocean": {
        "tlo": "linear-gradient(135deg, #e0f7fa, #b2ebf2, #80deea, #b3e5fc)",
        "karta": "rgba(255, 255, 255, 0.75)", "panel": "#e6fafc", "tekst": "#0b3d4a", "akcent": "#00838f",
    },
    "🌅 Zachód słońca": {
        "tlo": "linear-gradient(135deg, #ffecd2, #fcb69f, #ff9a9e, #fad0c4)",
        "karta": "rgba(255, 255, 255, 0.75)", "panel": "#fff3ea", "tekst": "#4a1f0b", "akcent": "#e8590c",
    },
    "🌿 Las": {
        "tlo": "linear-gradient(135deg, #e8f5e9, #c8e6c9, #a5d6a7, #dcedc8)",
        "karta": "rgba(255, 255, 255, 0.78)", "panel": "#f1f8f1", "tekst": "#1b3a1d", "akcent": "#2e7d32",
    },
    "🌙 Nocny": {
        "tlo": "linear-gradient(135deg, #1e1e2f, #2d2b55, #1a1a40, #3b2f63)",
        "karta": "rgba(255, 255, 255, 0.10)", "panel": "#232340", "tekst": "#f1f1f6", "akcent": "#a78bfa",
    },
    "❄️ Zima": {
        "tlo": "linear-gradient(135deg, #e6f0ff, #ffffff, #d6e4ff, #f0f6ff)",
        "karta": "rgba(255, 255, 255, 0.85)", "panel": "#f7faff", "tekst": "#1e2a44", "akcent": "#3b82f6",
    },
}
NAZWY_MOTYWOW = list(MOTYWY)


def wstrzyknij_css(motyw, animowane_tlo):
    """Wstawia na stronę style CSS dla wybranego motywu i animacji."""
    m = MOTYWY[motyw]
    animacja_tla = "przesuwaj-tlo 18s ease infinite" if animowane_tlo else "none"

    st.markdown(f"""
<style>
/* ---------- Tło i kolory ---------- */
.stApp {{
    background: {m['tlo']};
    background-size: 400% 400%;
    animation: {animacja_tla};
    transition: background 0.8s ease;
}}
@keyframes przesuwaj-tlo {{
    0%   {{ background-position: 0% 50%; }}
    50%  {{ background-position: 100% 50%; }}
    100% {{ background-position: 0% 50%; }}
}}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stMetricDelta"] p, [data-testid="stMetricDelta"] div {{ color: inherit !important; }}
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label,
[data-testid="stWidgetLabel"], [data-testid="stHeading"],
[data-testid="stMetricValue"], [data-testid="stMetricLabel"],
[data-testid="stCaptionContainer"] {{
    color: {m['tekst']};
}}
[data-testid="stSidebar"] {{
    background: {m['panel']};
    border-right: 1px solid rgba(128, 128, 128, 0.15);
}}
[data-testid="stSidebar"] * {{ color: {m['tekst']}; }}
[data-testid="stSidebar"] input, [data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] * {{
    color: #1f2937;
}}

/* ---------- Tytuł z mieniącym się gradientem ---------- */
.tytul {{
    font-size: 2.1rem; font-weight: 800; margin-bottom: 0;
    background: linear-gradient(90deg, {m['akcent']}, #ff6ec4, #7873f5, {m['akcent']});
    background-size: 300% auto;
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: mieni-sie 6s linear infinite;
}}
@keyframes mieni-sie {{ to {{ background-position: 300% center; }} }}
.pudelko {{
    display: inline-block; -webkit-text-fill-color: initial; animation: podskok 2.5s ease-in-out infinite; }}
@keyframes podskok {{
    0%, 100% {{ transform: translateY(0) rotate(0deg); }}
    50%      {{ transform: translateY(-8px) rotate(-6deg); }}
}}

/* ---------- Karty statystyk ---------- */
[data-testid="stMetric"] {{
    background: {m['karta']};
    border-radius: 16px; padding: 14px 16px;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.08);
    animation: wjazd-z-dolu 0.6s ease both;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}}
[data-testid="stMetric"]:hover {{
    transform: translateY(-4px);
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.15);
}}
[data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {{ animation-delay: 0.1s; }}
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {{ animation-delay: 0.2s; }}
[data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {{ animation-delay: 0.3s; }}
@keyframes wjazd-z-dolu {{
    from {{ opacity: 0; transform: translateY(16px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
}}

/* ---------- Formularz i przyciski ---------- */
[data-testid="stForm"] {{
    background: {m['karta']};
    border: none; border-radius: 18px;
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.08);
}}
.stButton button, [data-testid="stFormSubmitButton"] button,
[data-testid="stDownloadButton"] button {{
    border-radius: 12px;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}}
.stButton button:hover, [data-testid="stFormSubmitButton"] button:hover,
[data-testid="stDownloadButton"] button:hover {{
    transform: translateY(-2px) scale(1.03);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.18);
}}
.stButton button:active, [data-testid="stFormSubmitButton"] button:active {{
    transform: scale(0.96);
}}
[data-testid="stBaseButton-primaryFormSubmit"],
[data-testid="stBaseButton-primary"] {{
    background: {m['akcent']} !important; border-color: {m['akcent']} !important;
}}
[data-testid="stBaseButton-primaryFormSubmit"] *, [data-testid="stBaseButton-primary"] * {{
    color: #fff !important;
}}

/* ---------- Animowane komunikaty ---------- */
.komunikat {{
    display: flex; align-items: center; gap: 14px;
    padding: 14px 18px; border-radius: 14px; margin: 8px 0 4px;
    font-weight: 600; overflow: hidden; position: relative;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.10);
}}
.komunikat .ikona {{ font-size: 1.8rem; display: inline-block; }}
.komunikat.sukces {{ background: #e6f9ed; color: #14532d; border-left: 6px solid #22c55e; }}
.komunikat.blad   {{ background: #fdecec; color: #7f1d1d; border-left: 6px solid #ef4444; }}
.komunikat.info   {{ background: #e8f0fe; color: #1e3a8a; border-left: 6px solid #3b82f6; }}

/* przyjęcie – paczka wpada do magazynu */
.anim-przyjecie {{ animation: wsun-sie 0.5s ease both; }}
.anim-przyjecie .ikona {{ animation: wpadnij 0.9s cubic-bezier(.3, 1.6, .5, 1) both; }}
@keyframes wpadnij {{
    0%   {{ transform: translateY(-50px) scale(0.4); opacity: 0; }}
    60%  {{ transform: translateY(6px) scale(1.15); opacity: 1; }}
    100% {{ transform: translateY(0) scale(1); }}
}}

/* wydanie – ciężarówka odjeżdża z towarem */
.anim-wydanie {{ animation: wsun-sie 0.5s ease both; }}
.anim-wydanie .ikona {{ animation: odjedz 1.6s ease-in-out both; }}
@keyframes odjedz {{
    0%   {{ transform: translateX(0); }}
    15%  {{ transform: translateX(-6px); }}
    70%  {{ transform: translateX(120px); opacity: 1; }}
    71%  {{ transform: translateX(-60px); opacity: 0; }}
    100% {{ transform: translateX(0); opacity: 1; }}
}}

/* usunięcie – kosz się kołysze */
.anim-usuniecie {{ animation: wsun-sie 0.5s ease both; }}
.anim-usuniecie .ikona {{ animation: kolysz 0.8s ease both; }}
@keyframes kolysz {{
    0%, 100% {{ transform: rotate(0); }}
    25% {{ transform: rotate(-18deg); }}
    50% {{ transform: rotate(14deg); }}
    75% {{ transform: rotate(-8deg); }}
}}

/* błąd – komunikat się trzęsie */
.anim-blad {{ animation: trzes 0.5s ease both; }}
@keyframes trzes {{
    0%, 100% {{ transform: translateX(0); }}
    20%, 60% {{ transform: translateX(-10px); }}
    40%, 80% {{ transform: translateX(10px); }}
}}

@keyframes wsun-sie {{
    from {{ opacity: 0; transform: translateY(-12px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
}}

/* pasek „ładowania” pod komunikatem sukcesu */
.komunikat.sukces::after {{
    content: ""; position: absolute; left: 0; bottom: 0; height: 4px;
    background: #22c55e; animation: pasek 2.5s linear both;
}}
@keyframes pasek {{ from {{ width: 0; }} to {{ width: 100%; }} }}

/* tabela i wykres pojawiają się płynnie */
[data-testid="stDataFrame"], [data-testid="stVegaLiteChart"] {{
    animation: wjazd-z-dolu 0.5s ease both;
}}
</style>
""", unsafe_allow_html=True)


def pokaz_komunikat(rodzaj, tekst, animacja, licznik):
    """Wyświetla animowany komunikat (HTML + CSS)."""
    ikony = {"przyjecie": "📥", "wydanie": "🚚", "usuniecie": "🗑️",
             "blad": "⛔", "info": "🔄"}
    st.markdown(
        f'<div class="komunikat {rodzaj} anim-{animacja}" data-n="{licznik}">'
        f'<span class="ikona">{ikony.get(animacja, "ℹ️")}</span>'
        f'<span>{html.escape(tekst)}</span></div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Stan sesji (wykonywany tylko raz na sesję)
# ---------------------------------------------------------------------------

def inicjalizuj_stan():
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)
    st.session_state["historia"] = []
    st.session_state["komunikat"] = None
    st.session_state["zmiana_sumy"] = None


if "towary" not in st.session_state:
    inicjalizuj_stan()
st.session_state.setdefault("motyw", NAZWY_MOTYWOW[0])
st.session_state.setdefault("licznik", 0)
st.session_state.setdefault("efekt", None)


def ustaw_komunikat(rodzaj, tekst, animacja):
    st.session_state["licznik"] += 1
    st.session_state["komunikat"] = (rodzaj, tekst, animacja)


def dodaj_do_historii(operacja, nazwa, ilosc):
    st.session_state["historia"].append({
        "czas": datetime.now().strftime("%H:%M:%S"),
        "operacja": operacja,
        "towar": nazwa,
        "ilość": ilosc,
    })


def wykonaj_operacje():
    """
    Callback formularza – uruchamia się PRZED narysowaniem strony,
    dzięki czemu tabela i statystyki od razu pokazują aktualny stan.
    """
    operacja = st.session_state["f_operacja"]
    ilosc = int(st.session_state["f_ilosc"])
    towary = st.session_state["towary"]

    try:
        nazwa = magazyn.normalizuj_nazwe(st.session_state["f_nazwa"])
        nowy_towar = not (towary["nazwa"] == nazwa).any()

        if operacja == "Przyjęcie":
            st.session_state["towary"] = magazyn.przyjecie(towary, nazwa, ilosc)
            tekst = f"Pomyślnie przyjęto {ilosc} szt. towaru: '{nazwa}'."
            animacja, zmiana = "przyjecie", ilosc
            st.session_state["efekt"] = ("toast", f"📥 +{ilosc} szt. {nazwa}")
            if nowy_towar:
                st.session_state["efekt"] = ("balony", f"🎉 Nowy towar w magazynie: {nazwa}")
        elif operacja == "Wydanie":
            st.session_state["towary"] = magazyn.wydanie(towary, nazwa, ilosc)
            tekst = f"Pomyślnie wydano {ilosc} szt. towaru: '{nazwa}'."
            animacja, zmiana = "wydanie", -ilosc
            st.session_state["efekt"] = ("toast", f"🚚 −{ilosc} szt. {nazwa}")
        else:
            stan = int(towary.loc[towary["nazwa"] == nazwa, "liczba"].sum())
            st.session_state["towary"] = magazyn.usun_towar(towary, nazwa)
            tekst = f"Usunięto towar '{nazwa}' z magazynu."
            animacja, zmiana, ilosc = "usuniecie", -stan, None
            st.session_state["efekt"] = ("toast", f"🗑️ Usunięto: {nazwa}")

        dodaj_do_historii(operacja, nazwa, ilosc)
        st.session_state["zmiana_sumy"] = zmiana
        ustaw_komunikat("sukces", tekst, animacja)
        st.session_state["f_nazwa"] = ""
    except ValueError as e:
        ustaw_komunikat("blad", str(e), "blad")


def nastepny_motyw():
    i = NAZWY_MOTYWOW.index(st.session_state["motyw"])
    st.session_state["motyw"] = NAZWY_MOTYWOW[(i + 1) % len(NAZWY_MOTYWOW)]
    st.session_state["efekt"] = ("motyw", None)


def zmieniono_motyw():
    st.session_state["efekt"] = ("motyw", None)


def przywroc_stan():
    inicjalizuj_stan()
    ustaw_komunikat("info", "Przywrócono początkowy stan magazynu.", "info")


# ---------------------------------------------------------------------------
# Panel boczny – ustawienia i wygląd
# ---------------------------------------------------------------------------

with st.sidebar:
    st.header("🎨 Wygląd")
    st.button("🎨 Zmień tło", on_click=nastepny_motyw, width="stretch", type="primary")
    st.selectbox("Motyw:", NAZWY_MOTYWOW, key="motyw", on_change=zmieniono_motyw)
    animowane_tlo = st.toggle("Animowane tło", value=True)
    efekty = st.toggle("Efekty specjalne (balony, śnieg)", value=True)

    st.divider()
    st.header("⚙️ Ustawienia")
    prog = st.number_input("Próg niskiego stanu (szt.):", min_value=0, step=1, value=10)
    st.button("🔄 Przywróć stan początkowy", on_click=przywroc_stan, width="stretch")

wstrzyknij_css(st.session_state["motyw"], animowane_tlo)

# Efekty jednorazowe (po operacji lub zmianie motywu)
efekt = st.session_state.pop("efekt", None)
if efekt:
    typ, tekst = efekt
    if typ == "toast":
        st.toast(tekst)
    elif typ == "balony":
        st.toast(tekst)
        if efekty:
            st.balloons()
    elif typ == "motyw":
        st.toast(f"Motyw: {st.session_state['motyw']}")
        if efekty and st.session_state["motyw"] == "❄️ Zima":
            st.snow()


# ---------------------------------------------------------------------------
# Nagłówek i statystyki
# ---------------------------------------------------------------------------

st.markdown(
    '<h1 class="tytul">System Zarządzania Magazynem <span class="pudelko">📦</span></h1>',
    unsafe_allow_html=True,
)
st.subheader("Etap 1: Praca wyłącznie w pamięci aplikacji")

towary = st.session_state["towary"]
stat = magazyn.statystyki(towary, prog)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Pozycje", stat["pozycje"])
k2.metric("Suma sztuk", stat["suma"], delta=st.session_state.get("zmiana_sumy"))
k3.metric("Niski stan", stat["niski_stan"])
k4.metric("Brak (0 szt.)", stat["brak"])


# ---------------------------------------------------------------------------
# Formularz operacji
# ---------------------------------------------------------------------------

st.markdown("### Nowa operacja")
with st.form("operacja_form"):
    st.text_input(
        "Nazwa towaru:", key="f_nazwa",
        placeholder="np. kawa mielona",
        help="Istniejące towary: " + ", ".join(towary["nazwa"]) if not towary.empty else None,
    )
    c1, c2 = st.columns(2)
    c1.number_input("Ilość:", min_value=1, step=1, value=1, key="f_ilosc",
                    help="Przy usuwaniu towaru ilość jest pomijana.")
    c2.selectbox("Typ operacji:", OPERACJE, key="f_operacja")

    st.form_submit_button("Zatwierdź", on_click=wykonaj_operacje, type="primary")

komunikat = st.session_state.get("komunikat")
if komunikat:
    pokaz_komunikat(*komunikat, st.session_state["licznik"])
    st.session_state["komunikat"] = None


# ---------------------------------------------------------------------------
# Stan magazynu
# ---------------------------------------------------------------------------

st.markdown("### Aktualny stan magazynu")

f1, f2 = st.columns([3, 2])
fraza = f1.text_input("🔍 Szukaj towaru:", placeholder="wpisz fragment nazwy")
tylko_niski = f2.checkbox("Tylko niski stan", value=False)

widok = magazyn.wyszukaj(towary, fraza)
if tylko_niski:
    widok = widok[widok["liczba"] <= prog]

widok = widok.assign(
    status=widok["liczba"].map(
        lambda x: "❌ brak" if x == 0 else ("⚠️ niski" if x <= prog else "✅ OK")
    )
)

if widok.empty:
    st.warning("Brak towarów spełniających kryteria.")
else:
    maks = max(int(towary["liczba"].max()), 1)
    st.dataframe(
        widok,
        hide_index=True,
        width="stretch",
        column_config={
            "nazwa": st.column_config.TextColumn("Nazwa"),
            "liczba": st.column_config.ProgressColumn(
                "Ilość (szt.)", format="%d", min_value=0, max_value=maks,
            ),
            "status": st.column_config.TextColumn("Status"),
        },
    )

# Dodatkowa funkcja: statystyka
st.info(f"Łączna suma wszystkich zapasów w magazynie: **{stat['suma']}** szt.")

if stat["niski_stan"]:
    niskie = magazyn.towary_ponizej_progu(towary, prog)
    st.warning("Do zamówienia (stan ≤ " + str(prog) + " szt.): "
               + ", ".join(f"{r.nazwa} ({r.liczba})" for r in niskie.itertuples()))

st.download_button(
    "⬇️ Pobierz stan magazynu (CSV)",
    data=magazyn.do_csv(towary),
    file_name="stan_magazynu.csv",
    mime="text/csv",
)


# ---------------------------------------------------------------------------
# Wykres i historia
# ---------------------------------------------------------------------------

if not towary.empty:
    with st.expander("📊 Wykres stanów magazynowych", expanded=True):
        st.bar_chart(towary.set_index("nazwa")["liczba"], y_label="szt.",
                     color=MOTYWY[st.session_state["motyw"]]["akcent"])

with st.expander(f"🕑 Historia operacji ({len(st.session_state['historia'])})"):
    if st.session_state["historia"]:
        historia = pd.DataFrame(st.session_state["historia"][::-1])
        st.dataframe(historia, hide_index=True, width="stretch")
    else:
        st.caption("Nie wykonano jeszcze żadnych operacji.")
