import os
import sqlite3

DB_FAIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dula.db")

ühendus = sqlite3.connect(DB_FAIL)
ühendus.row_factory = sqlite3.Row
ühendus.execute("Pragma foreign_keys = ON")

ühendus.executescript("""
CREATE TABLE IF NOT EXISTS harjumused (
    nimi TEXT PRIMARY KEY
);
CREATE TABLE IF NOT EXISTS taidetud (
    nimi    TEXT NOT NULL REFERENCES harjumused(nimi) ON DELETE CASCADE,
    kuupaev TEXT NOT NULL,
    PRIMARY KEY (nimi, kuupaev)
);
CREATE TABLE IF NOT EXISTS treeningud (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    kuupaev    TEXT NOT NULL,
    harjutus   TEXT NOT NULL,
    raskus     REAL NOT NULL,
    kordused   INTEGER NOT NULL,
    seeriad    INTEGER NOT NULL,
    kommentaar TEXT NOT NULL DEFAULT ''
);
""")
ühendus.commit()


def lae_harjumused():
    read = ühendus.execute("SELECT nimi FROM harjumused ORDER by rowid").fetchall()
    return [rida["nimi"] for rida in read]

def lae_täidetud():
    read = ühendus.execute("SELECT nimi, kuupaev FROM taidetud ORDER BY kuupaev").fetchall()
    return [[rida["nimi"], rida["kuupaev"]] for rida in read]

def lisa_harjumus(nimi):
    ühendus.execute("INSERT OR IGNORE INTO harjumused (nimi) VALUES (?)", (nimi,))
    ühendus.commit()

def kustuta_harjumus(nimi):
    ühendus.execute("DELETE FROM harjumused WHERE nimi = ?", (nimi,))
    ühendus.commit()

def lisa_täidetud(nimi, kuupäev):
    ühendus.execute("INSERT OR IGNORE INTO taidetud (nimi, kuupaev) VALUES (?, ?)", (nimi, kuupäev))
    ühendus.commit()

def eemalda_täidetud(nimi, kuupäev):
    ühendus.execute("DELETE FROM taidetud WHERE nimi = ? AND kuupaev = ?", (nimi, kuupäev))
    ühendus.commit()




def lae_treeningud():
    read = ühendus.execute("SELECT * FROM treeningud ORDER BY kuupaev DESC, id DESC").fetchall()

    return [{
        "id": rida["id"],
        "kuupäev": rida["kuupaev"],
        "harjutus": rida["harjutus"],
        "raskus": rida["raskus"],
        "kordused": rida["kordused"],
        "seeriad": rida["seeriad"],
        "kommentaar": rida["kommentaar"],
    } for rida in read]


def lisa_treening(kuupäev, harjutus, raskus, kordused, seeriad, kommentaar):
    kursor = ühendus.execute(
        "INSERT INTO treeningud (kuupaev, harjutus, raskus, kordused, seeriad, kommentaar)"
        "VALUES (?, ?, ?, ?, ?, ?)",
        (kuupäev, harjutus, raskus, kordused, seeriad, kommentaar))
    ühendus.commit()
    return kursor.lastrowid


def kustuta_treening(id):
    ühendus.execute("DELETE FROM treeningud WHERE id = ?", (id,))
    ühendus.commit()


