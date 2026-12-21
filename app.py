%%writefile app.py
"""
Interfejs użytkownika w Streamlit do zarządzania stanami magazynowymi.
"""
import streamlit as st
import magazyn

st.set_page_config(page_title="Zarządzanie Magazynem - Etap 1", layout="centered")

st.title("System Zarządzania Magazynem 📦")
st.subheader("Etap 1: Praca wyłącznie w pamięci aplikacji")

# Inicjalizacja stanu sesji (wykonywana tylko raz na sesję)
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Formularz transakcji
st.markdown("### Nowa operacja")
with st.form("operacja_form"):
    nazwa_towaru = st.text_input("Nazwa towaru:", "").strip()
    ilosc = st.number_input("Ilość:", min_value=1, step=1, value=1)
    operacja = st.selectbox("Typ operacji:", ["Przyjęcie", "Wydanie"])
    
    przycisk_wykonaj = st.form_submit_button("Zatwierdź")

if przycisk_wykonaj:
    if not nazwa_towaru:
        st.error("Proszę podać nazwę towaru!")
    else:
        try:
            if operacja == "Przyjęcie":
                st.session_state["towary"] = magazyn.przyjecie(
                    st.session_state["towary"], nazwa_towaru, ilosc
                )
                st.success(f"Pomyślnie przyjęto {ilosc} szt. towaru: '{nazwa_towaru.lower()}'.")
            elif operacja == "Wydanie":
                st.session_state["towary"] = magazyn.wydanie(
                    st.session_state["towary"], nazwa_towaru, ilosc
                )
                st.success(f"Pomyślnie wydano {ilosc} szt. towaru: '{nazwa_towaru.lower()}'.")
        except ValueError as e:
            st.error(str(e))

# Wizualizacja aktualnego stanu magazynu
st.markdown("### Aktualny stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True)

# Dodatkowa funkcja: statystyka
laczny_zapas = magazyn.oblicz_sume_zapasow(st.session_state["towary"])
st.info(f"Łączna suma wszystkich zapasów w magazynie: **{laczny_zapas}** szt.")
