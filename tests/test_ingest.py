from app.ingest import chunk_text

def test_two_paragraphs():
    assert chunk_text("Leave policy.\n\nTravel policy.") == ["Leave policy.", "Travel policy."]

def test_extra_blank_lines():
    assert chunk_text("One.\n\n\n\n\nTwo.\n\n") == ["One.", "Two."]

def test_empty_text():
    assert chunk_text("") == []