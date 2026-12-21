%%writefile magazyn.py
"""
Moduł zawierający czystą logikę biznesową zarządzania magazynem.
Operuje wyłącznie na strukturach danych pandas DataFrame.
"""
import random
import pandas as pd

def generuj_towary(seed=42):
    """
    Generuje początkowy stan magazynu z losowymi wartościami.
    Używa seedu dla zapewnienia powtarzalności wyników.
    """
    rng = random.Random(seed)
    
    # Przykładowe towary dla magazynu spożywczo-przemysłowego
    przykladowe_nazwy = [
        "chleb żytni", "mleko 3.2%", "masło ekstra", 
        "kawa mielona", "herbata czarna", "cukier biały",
        "ser gouda", "jaja wolny wybieg"
    ]
    
    dane = []
    for nazwa in przykladowe_nazwy:
        # Losowa liczba sztuk na start w przedziale od 5 do 30
        liczba = rng.randint(5, 30)
        dane.append({"nazwa": nazwa, "liczba": liczba})
        
    return pd.DataFrame(dane)

def przyjecie(df, nazwa, n):
    """
    Przyjmuje towar do magazynu. Jeśli towar istnieje, zwiększa ilość.
    Jeśli nie istnieje, dopisuje go na koniec tabeli.
    Zwraca kopię zmodyfikowanego DataFrame.
    """
    df_copy = df.copy()
    nazwa_clean = str(nazwa).strip().lower()
    
    if n <= 0:
        raise ValueError("Ilość przyjęcia musi być większa od 0.")
        
    # Sprawdzenie czy towar już istnieje w magazynie
    maska = df_copy["nazwa"] == nazwa_clean
    if maska.any():
        df_copy.loc[maska, "liczba"] += n
    else:
        # Dopisanie nowego wiersza za pomocą pd.concat (zgodnie z wymaganiem)
        nowy_towar = pd.DataFrame([{"nazwa": nazwa_clean, "liczba": n}])
        df_copy = pd.concat([df_copy, nowy_towar], ignore_index=True)
        
    return df_copy

def wydanie(df, nazwa, n):
    """
    Wydaje towar z magazynu. Jeśli brak towaru lub ilość jest zbyt mała,
    zgłasza ValueError. Przy stanie 0 towar pozostaje w tabeli.
    Zwraca kopię zmodyfikowanego DataFrame.
    """
    df_copy = df.copy()
    nazwa_clean = str(nazwa).strip().lower()
    
    if n <= 0:
        raise ValueError("Ilość wydania musi być większa od 0.")
        
    maska = df_copy["nazwa"] == nazwa_clean
    if not maska.any():
        raise ValueError(f"Błąd: Towar '{nazwa_clean}' nie istnieje w magazynie!")
        
    obecna_ilosc = df_copy.loc[maska, "liczba"].values[0]
    if obecna_ilosc < n:
        raise ValueError(f"Błąd: Brak wystarczającej ilości towaru '{nazwa_clean}' (dostępne: {obecna_ilosc}).")
        
    df_copy.loc[maska, "liczba"] -= n
    return df_copy

def oblicz_sume_zapasow(df):
    """
    Dodatkowa funkcja analityczna (Wymaganie nr 6):
    Sumuje łączną liczbę sztuk wszystkich produktów na magazynie.
    """
    return int(df["liczba"].sum())
