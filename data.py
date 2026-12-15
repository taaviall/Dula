import sqlite3

db_nimi = "harjumused.db"
connection = sqlite3.connect(db_nimi)

def init_db():
    connection.execute("""
        CREATE TABLE IF NOT EXISTS harjumused (
            nimi TEXT NOT NULL UNIQUE
        )
    """)
    
    connection.execute("""
        CREATE TABLE IF NOT EXISTS täitmised (
            nimi TEXT NOT NULL,
            kuupäev TEXT NOT NULL,
            UNIQUE (nimi, kuupäev)
        )
    """)
        
    connection.commit()

def lisa_harjumus(nimi):
    connection.execute(
        "INSERT OR IGNORE INTO harjumused (nimi) VALUES (?)",
        (nimi,)
    )
    connection.commit()
    
def kustuta_harjumus(nimi):
    connection.execute("DELETE FROM harjumused WHERE nimi = ?", (nimi,))
    connection.execute("DELETE FROM täitmised WHERE nimi = ?", (nimi,))
    connection.commit()

def harjumuste_list():
    read = connection.execute("SELECT nimi FROM harjumused").fetchall()
    return [rida[0] for rida in read]   # ['Lugemine', 'Veejoomine']

def vaheta_täidetud(nimi, kuupäev):
    try:
        connection.execute(
            "INSERT INTO täitmised (nimi, kuupäev) VALUES (?, ?)",
            (nimi, kuupäev)
        )
    except sqlite3.IntegrityError:
        connection.execute(
            "DELETE FROM täitmised WHERE nimi = ? AND kuupäev = ?",
            (nimi, kuupäev)
        )
    connection.commit()

def täitmiste_list():
    return connection.execute("SELECT nimi, kuupäev FROM täitmised").fetchall()

