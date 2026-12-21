import streamlit as st
import pandas as pd
import magazyn

# Ustawienie nagłówka aplikacji
st.set_page_config(page_title="Magazyn Jaboli 1.0", layout="centered")

# Panel boczny - Kontrola motywu (Jasny / Ciemny)
st.sidebar.title("⚙️ Ustawienia")
motyw = st.sidebar.selectbox("Wybierz motyw aplikacji", options=["Jasny", "Ciemny"])

# Wstrzyknięcie prostego CSS w zależności od wybranego motywu
if motyw == "Ciemny":
    st.markdown("""
        <style>
        .stApp {
            background-color: #0F172A;
            color: #F8FAFC;
        }
        </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <style>
        .stApp {
            background-color: #FFFFFF;
            color: #000000;
        }
        </style>
    """, unsafe_allow_html=True)

st.title("📦 System Zarządzania Magazynem Jaboli")
st.write("Etap 1: Wersja demonstracyjna w pamięci RAM (Z obsługą cen i motywów)")

# Inicjalizacja stanu sesji (st.session_state) - generowanie tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state["towary"] = magazyn.generuj_towary(seed=42)

# Umieszczenie wyboru operacji na samej górze poza formularzem pozwala na natychmiastową reakcję interfejsu (rerun) i ukrywanie/pokazywanie pól
typ_operacji = st.selectbox("Typ operacji", options=["Przyjęcie", "Wydanie"])

# Formularz do wykonywania operacji (st.form)
with st.form("formularz_operacji"):
    st.subheader(f"Zgłoś ruch: {typ_operacji}")

    # Pola formularza
    nazwa_towaru = st.text_input("Nazwa towaru", help="Wpisz nazwę nowego lub istniejącego produktu")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)

    # Warunkowe wyświetlanie ceny w zależności od wybranego typu operacji na samej górze
    cena = 0.0
    if typ_operacji == "Przyjęcie":
        cena = st.number_input("Cena jednostkowa (PLN)", min_value=0.0, step=0.1, value=0.0, format="%.2f")

    # Przycisk wysyłający formularz
    submit_button = st.form_submit_button(label="Zatwierdź")

# Obsługa zdarzenia zatwierdzenia formularza
if submit_button:
    if not nazwa_towaru.strip():
        st.error("Nazwa towaru nie może być pusta!")
    else:
        try:
            if typ_operacji == "Przyjęcie":
                st.session_state["towary"] = magazyn.przyjecie(
                    st.session_state["towary"],
                    nazwa_towaru,
                    ilosc,
                    cena if cena > 0 else None
                )
                st.success(f"Pomyślnie przyjęto {ilosc} szt. towaru: '{nazwa_towaru.strip()}'")
            elif typ_operacji == "Wydanie":
                st.session_state["towary"] = magazyn.wydanie(
                    st.session_state["towary"],
                    nazwa_towaru,
                    ilosc
                )
                st.success(f"Pomyślnie wydano {ilosc} szt. towaru: '{nazwa_towaru.strip()}'")
        except ValueError as e:
            st.error(f"Błąd operacji: {e}")

# Wyświetlanie tabeli ze stanem magazynowym pod formularzem
st.subheader("📋 Aktualny stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True)

# Sekcja dodatkowych statystyk
st.subheader("📊 Podsumowanie analityczne")
stats = magazyn.statystyki_magazynu(st.session_state["towary"])
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Suma wszystkich artykułów", value=stats["suma_sztuk"])
with col2:
    st.metric(label="Najliczniejszy produkt", value=stats["najpopularniejszy"])
with col3:
    st.metric(label="Łączna wartość magazynu", value=f"{stats['wartosc_magazynu']:.2f} zł")
