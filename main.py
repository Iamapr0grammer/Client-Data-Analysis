import pandas as pd
import sqlite3

# wczytaj arkusz Excela
excel_file = pd.ExcelFile("Task_2_data.xlsx")

# stwórz zmienne, reprezentujące dwa stoły w pliku excel
contact_history = pd.read_excel("Task_2_data.xlsx", sheet_name="CONTACT_HISTORY_TABLE")
transactions = pd.read_excel("Task_2_data.xlsx", sheet_name="TRANSACTIONS_TABLE")


# przerzucam dane z pandas do SQL

# utwórz (lub połącz się) z bazą danych SQLite
conn = sqlite3.connect("moja_baza.db") # tworzę połączenie, conn

# przenieś dane z excela do nowo stworzonej bazy danych SQL
contact_history.to_sql("CONTACT_HISTORY_TABLE", conn, if_exists="replace", index=False)
transactions.to_sql("TRANSACTIONS_TABLE", conn, if_exists="replace", index=False)


# =========================================================================================================================

# LETS START !

# oddzielnik, bym łatwiej mógł oddzielić dane z poprzedniej iteracji programu
print("==========================================================")

# zrobię funkcję na czytanie bazy danych SQL dla łatwiejszego użycia
def SQL(query):
    wynik = pd.read_sql_query(query, conn)
    return wynik



# Ile klientów było częścią kampani reklamowej? 631
print(
    SQL(
    """
    SELECT COUNT(DISTINCT ch.CUSTOMER_ID) AS customers_with_sent
    FROM CONTACT_HISTORY_TABLE ch
    WHERE ch.STATUS = 'Sent';
    """))

# Ile klientów NIE było częścią kampani reklamowej? 631
print(
    SQL(
    """
    SELECT COUNT(DISTINCT ch.CUSTOMER_ID) AS customers_with_control
    FROM CONTACT_HISTORY_TABLE ch
    WHERE ch.STATUS = 'Control';
    """))

# Ile klientów kupiło coś, i byli częścią kampani reklamowej? 631
print(
    SQL(
    """
    SELECT COUNT(DISTINCT ch.CUSTOMER_ID) AS customers_with_purchase_and_sent
    FROM CONTACT_HISTORY_TABLE ch
    JOIN TRANSACTIONS_TABLE t
    ON ch.CUSTOMER_ID = t.CUSTOMER_ID
    WHERE ch.STATUS = 'Sent';
    """))

# Ile klientów kupiło coś, i NIE byli częścią kampani reklamowej? 233
print(
    SQL(
    """
    SELECT COUNT(DISTINCT ch.CUSTOMER_ID) AS customers_with_purchase_and_control
    FROM CONTACT_HISTORY_TABLE ch
    JOIN TRANSACTIONS_TABLE t
    ON ch.CUSTOMER_ID = t.CUSTOMER_ID
    WHERE ch.STATUS = 'Control';
    """))


# Ile wydali w sumie klienci, którzy byli częścią kampani reklamowej? 59892.51
# użyje COALESCE, na wypadek, gdyby brakowało danych
print(
    SQL(
    """
    SELECT COALESCE(SUM(t.PURCHASE_AMOUNT), 0) AS total_purchase_sent
    FROM TRANSACTIONS_TABLE t
    JOIN CONTACT_HISTORY_TABLE ch
    ON ch.CUSTOMER_ID = t.CUSTOMER_ID
    WHERE ch.STATUS = 'Sent';
    """))


# Teraz Ile wydali w sumie klienci, którzy NIE byli częścią kampani reklamowej? 20273.81
print(
    SQL(
    """
    SELECT COALESCE(SUM(t.PURCHASE_AMOUNT), 0) AS total_purchase_control
    FROM TRANSACTIONS_TABLE t
    JOIN CONTACT_HISTORY_TABLE ch
    ON ch.CUSTOMER_ID = t.CUSTOMER_ID
    WHERE ch.STATUS = 'Control';
    """))


# kiedy klienci, któzy byli częścią kampani reklamowej, zaczęli swoje zakupy? Może robili to wcześniej?
print(
    SQL(
    """
    SELECT 
    ch.STATUS,
    DATE(AVG(julianday(t.PURCHASE_DATE))) AS avg_purchase_date
    FROM CONTACT_HISTORY_TABLE ch
    JOIN TRANSACTIONS_TABLE t
    ON ch.CUSTOMER_ID = t.CUSTOMER_ID
    GROUP BY ch.STATUS;
    """))



# średnia wydatków ~ 87 dla Control
# średnia wydatków ~ 94 dla tych co Sent

# ~ 90% klientów, którzy byli częścią kampani reklamowej, zrobili zakupy
# ~ 77% klientów, którzy NIE byli częścią kampani reklamowej, zrobili zakupy

