import pandas as pd
import random

def generuj_towary(seed=42) -> pd.DataFrame:
    """
    Generuje początkowy stan magazynu jako pandas DataFrame z kolumnami 'nazwa', 'liczba' i 'cena'.
    Używa generatora pseudolosowego z ziarnem (seed) w celu powtarzalności.
    Wybrano wariant magazynu: Magazyn Jaboli (Tradycyjne polskie napoje owocowe).
    """
    rng = random.Random(seed)
    towary_domyslne = [
        "Sandomierski Mocny Czempion",
        "Leśny Dzban Wiśniowy",
        "Karafka Patykiem Pisana",
        "Złoty Amarena Premium",
        "Czar PGR-u (Porzeczka)",
        "Wino Markowe 'Lipki'",
        "Wściekły Snajper Jabłkowy",
        "Podlaski Kwas Chlebowy"
    ]

    # Tworzymy listę słowników z losowymi stanami początkowymi oraz losowymi cenami
    dane = []
    for towar in towary_domyslne:
        dane.append({
            "nazwa": towar,
            "liczba": rng.randint(10, 100),
            "cena": round(rng.uniform(4.50, 15.50), 2)  # Klimatyczny przedział cenowy
        })

    return pd.DataFrame(dane)

def przyjecie(df: pd.DataFrame, nazwa: str, n: int, cena: float = None) -> pd.DataFrame:
    """
    Przyjmuje towar do magazynu. Zwraca nowy DataFrame (kopia).
    Jeśli towar istnieje, zwiększa liczbę (opcjonalnie aktualizuje cenę, jeśli podano nową).
    Jeśli nie istnieje, dopisuje go na końcu z podaną ceną (lub domyślną 0.0).
    """
    df_nowy = df.copy()
    nazwa_szukana = nazwa.strip()

    maska = df_nowy['nazwa'].str.lower() == nazwa_szukana.lower()

    if maska.any():
        idx = df_nowy[maska].index[0]
        df_nowy.loc[idx, 'liczba'] += n
        if cena is not None and cena > 0:
            df_nowy.loc[idx, 'cena'] = cena
    else:
        nowa_cena = cena if (cena is not None and cena > 0) else 0.0
        nowy_rekord = pd.DataFrame([{"nazwa": nazwa_szukana, "liczba": n, "cena": nowa_cena}])
        df_nowy = pd.concat([df_nowy, nowy_rekord], ignore_index=True)

    return df_nowy

def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """
    Wydaje towar z magazynu. Zwraca nowy DataFrame (kopia).
    Zgłasza ValueError w przypadku braku towaru lub zbyt małej ilości.
    """
    df_nowy = df.copy()
    nazwa_szukana = nazwa.strip()

    maska = df_nowy['nazwa'].str.lower() == nazwa_szukana.lower()

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_szukana}' nie istnieje w magazynie.")

    idx = df_nowy[maska].index[0]
    stan_aktualny = df_nowy.loc[idx, 'liczba']

    if stan_aktualny < n:
        raise ValueError(f"Niewystarczająca ilość towaru '{df_nowy.loc[idx, 'nazwa']}'. Dostępne: {stan_aktualny}, próba wydania: {n}.")

    df_nowy.loc[idx, 'liczba'] -= n
    return df_nowy

def statystyki_magazynu(df: pd.DataFrame) -> dict:
    """
    Dodatkowa funkcja analityczna.
    Oblicza sumaryczną liczbę, całkowitą wartość magazynu oraz wskazuje najpopularniejszy produkt.
    """
    if df.empty:
        return {"suma_sztuk": 0, "najpopularniejszy": "Brak danych", "wartosc_magazynu": 0.0}

    suma_sztuk = int(df['liczba'].sum())
    najpopularniejszy_idx = df['liczba'].idxmax()
    najpopularniejszy = df.loc[najpopularniejszy_idx, 'nazwa']
    ilosc_najp = int(df.loc[najpopularniejszy_idx, 'liczba'])

    # Obliczanie wartości magazynu (cena * liczba)
    wartosc_magazynu = round((df['liczba'] * df['cena']).sum(), 2)

    return {
        "suma_sztuk": suma_sztuk,
        "najpopularniejszy": f"{najpopularniejszy} ({ilosc_najp} szt.)",
        "wartosc_magazynu": wartosc_magazynu
    }
