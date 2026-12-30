from pathlib import Path


def chunk_text(text):
    chunks = []
    for chunk in text.split("\n\n"):
        chunk = chunk.strip()
        if chunk:
            chunks.append(chunk)
    return chunks


def create_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            chunk_id TEXT PRIMARY KEY,
            file_name TEXT,
            content TEXT
        )
    """)
    conn.commit()


def save_chunks(conn, file_name, chunks):
    conn.execute("DELETE FROM chunks WHERE file_name = ?", (file_name,))
    for i, chunk in enumerate(chunks):
        chunk_id = f"{file_name}#{i}"
        conn.execute("INSERT INTO chunks VALUES (?, ?, ?)", (chunk_id, file_name, chunk))
    conn.commit()


def ingest_folder(conn, folder):
    for path in Path(folder).glob("*.txt"):
        text = path.read_text(encoding="utf-8")
        chunks = chunk_text(text)
        save_chunks(conn, path.name, chunks)