import sqlite3
from app.ingest import chunk_text, create_table, save_chunks

def test_two_paragraphs():
    assert chunk_text("Leave policy.\n\nTravel policy.") == ["Leave policy.", "Travel policy."]

def test_extra_blank_lines():
    assert chunk_text("One.\n\n\n\n\nTwo.\n\n") == ["One.", "Two."]

def test_empty_text():
    assert chunk_text("") == []


def test_chunks_are_saved():
    conn = sqlite3.connect(":memory:")
    create_table(conn)
    save_chunks(conn, "leave.txt", ["First.", "Second."])
    rows = conn.execute("SELECT * FROM chunks ORDER BY chunk_id").fetchall()
    assert rows == [
        ("leave.txt#0", "leave.txt", "First."),
        ("leave.txt#1", "leave.txt", "Second."),
    ]

def test_saving_twice_makes_no_duplicates():
    conn = sqlite3.connect(":memory:")
    create_table(conn)
    save_chunks(conn, "leave.txt", ["First.", "Second."])
    save_chunks(conn, "leave.txt", ["First.", "Second."])
    assert conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0] == 2

def test_edit_replaces_only_that_file():
    conn = sqlite3.connect(":memory:")
    create_table(conn)
    save_chunks(conn, "travel.txt", ["Book early."])
    save_chunks(conn, "leave.txt", ["Old one.", "Old two.", "Old three."])
    save_chunks(conn, "leave.txt", ["New."])
    rows = conn.execute("SELECT content FROM chunks ORDER BY chunk_id").fetchall()
    assert rows == [("New.",), ("Book early.",)]