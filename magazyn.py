"""
Moduł zawierający czystą logikę biznesową zarządzania magazynem.
Operuje wyłącznie na strukturach danych pandas DataFrame.

Wszystkie funkcje modyfikujące zwracają NOWY DataFrame (kopię),
oryginał pozostaje nietknięty.
"""
import random
from numbers import Integral

import pandas as pd

KOLUMNY = ["nazwa", "liczba"]

DOMYSLNE_NAZWY = (
    "chleb żytni", "mleko 3.2%", "masło ekstra",
    "kawa mielona", "herbata czarna", "cukier biały",
    "ser gouda", "jaja wolny wybieg",
)


# ---------------------------------------------------------------------------
# Funkcje pomocnicze (wewnętrzne)
# ---------------------------------------------------------------------------

def normalizuj_nazwe(nazwa):
    """
    Ujednolica nazwę towaru: usuwa spacje z brzegów, zamienia wielokrotne
    spacje na pojedyncze i zmienia litery na małe.
    Zgłasza ValueError, jeśli nazwa jest pusta.
    """
    nazwa_clean = " ".join(str(nazwa).split()).lower()
    if not nazwa_clean:
        raise ValueError("Błąd: Nazwa towaru nie może być pusta!")
    return nazwa_clean


def _sprawdz_ilosc(n, rodzaj):
    """Sprawdza, czy ilość jest dodatnią liczbą całkowitą."""
    if isinstance(n, bool) or not isinstance(n, Integral):
        raise ValueError(f"Błąd: Ilość {rodzaj} musi być liczbą całkowitą.")
    if n <= 0:
        raise ValueError(f"Błąd: Ilość {rodzaj} musi być większa od 0.")
    return int(n)


def _znajdz_indeks(df, nazwa_clean):
    """Zwraca indeks wiersza z danym towarem albo None, jeśli go nie ma."""
    trafienia = df.index[df["nazwa"] == nazwa_clean]
    return trafienia[0] if len(trafienia) else None


# ---------------------------------------------------------------------------
# Tworzenie magazynu
# ---------------------------------------------------------------------------

def pusty_magazyn():
    """Zwraca pusty magazyn z poprawnymi kolumnami i typami danych."""
    return pd.DataFrame({
        "nazwa": pd.Series(dtype="object"),
        "liczba": pd.Series(dtype="int64"),
    })


def generuj_towary(seed=42):
    """
    Generuje początkowy stan magazynu z losowymi wartościami.
    Używa seedu dla zapewnienia powtarzalności wyników.
    """
    rng = random.Random(seed)
    dane = {
        "nazwa": list(DOMYSLNE_NAZWY),
        # Losowa liczba sztuk na start w przedziale od 5 do 30
        "liczba": [rng.randint(5, 30) for _ in DOMYSLNE_NAZWY],
    }
    return pd.DataFrame(dane).astype({"liczba": "int64"})


# ---------------------------------------------------------------------------
# Operacje magazynowe
# ---------------------------------------------------------------------------

def przyjecie(df, nazwa, n):
    """
    Przyjmuje towar do magazynu. Jeśli towar istnieje, zwiększa ilość.
    Jeśli nie istnieje, dopisuje go na koniec tabeli.
    Zwraca kopię zmodyfikowanego DataFrame.
    """
    n = _sprawdz_ilosc(n, "przyjęcia")
    nazwa_clean = normalizuj_nazwe(nazwa)

    idx = _znajdz_indeks(df, nazwa_clean)
    if idx is not None:
        df_copy = df.copy()
        df_copy.at[idx, "liczba"] += n
        return df_copy

    # Dopisanie nowego wiersza za pomocą pd.concat (zgodnie z wymaganiem)
    nowy_towar = pd.DataFrame({"nazwa": [nazwa_clean], "liczba": [n]})
    if df.empty:
        return nowy_towar
    return pd.concat([df, nowy_towar], ignore_index=True)


def wydanie(df, nazwa, n):
    """
    Wydaje towar z magazynu. Jeśli brak towaru lub ilość jest zbyt mała,
    zgłasza ValueError. Przy stanie 0 towar pozostaje w tabeli.
    Zwraca kopię zmodyfikowanego DataFrame.
    """
    n = _sprawdz_ilosc(n, "wydania")
    nazwa_clean = normalizuj_nazwe(nazwa)

    idx = _znajdz_indeks(df, nazwa_clean)
    if idx is None:
        raise ValueError(f"Błąd: Towar '{nazwa_clean}' nie istnieje w magazynie!")

    obecna_ilosc = int(df.at[idx, "liczba"])
    if obecna_ilosc < n:
        raise ValueError(
            f"Błąd: Brak wystarczającej ilości towaru '{nazwa_clean}' "
            f"(dostępne: {obecna_ilosc}, żądane: {n})."
        )

    df_copy = df.copy()
    df_copy.at[idx, "liczba"] = obecna_ilosc - n
    return df_copy


def usun_towar(df, nazwa):
    """
    Całkowicie usuwa towar z magazynu (niezależnie od stanu).
    Zgłasza ValueError, jeśli towar nie istnieje.
    Zwraca kopię zmodyfikowanego DataFrame.
    """
    nazwa_clean = normalizuj_nazwe(nazwa)
    idx = _znajdz_indeks(df, nazwa_clean)
    if idx is None:
        raise ValueError(f"Błąd: Towar '{nazwa_clean}' nie istnieje w magazynie!")
    return df.drop(index=idx).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Analiza i raporty
# ---------------------------------------------------------------------------

def oblicz_sume_zapasow(df):
    """
    Dodatkowa funkcja analityczna (Wymaganie nr 6):
    Sumuje łączną liczbę sztuk wszystkich produktów na magazynie.
    """
    return int(df["liczba"].sum())


def towary_ponizej_progu(df, prog):
    """Zwraca towary, których stan jest mniejszy lub równy progowi."""
    return df[df["liczba"] <= prog].sort_values("liczba").reset_index(drop=True)


def wyszukaj(df, fraza):
    """Zwraca towary, których nazwa zawiera podaną frazę (bez względu na wielkość liter)."""
    fraza = " ".join(str(fraza).split()).lower()
    if not fraza:
        return df
    maska = df["nazwa"].str.contains(fraza, regex=False)
    return df[maska]


def statystyki(df, prog=5):
    """Zwraca słownik z podstawowymi statystykami magazynu."""
    if df.empty:
        return {"pozycje": 0, "suma": 0, "brak": 0, "niski_stan": 0,
                "najwiecej": None}
    return {
        "pozycje": len(df),
        "suma": oblicz_sume_zapasow(df),
        "brak": int((df["liczba"] == 0).sum()),
        "niski_stan": int((df["liczba"] <= prog).sum()),
        "najwiecej": df.at[df["liczba"].idxmax(), "nazwa"],
    }


def do_csv(df):
    """Zwraca zawartość magazynu jako CSV (bajty UTF-8, czytelne w Excelu)."""
    return df.to_csv(index=False, sep=";").encode("utf-8-sig")
