from app.services.retrieval import retrieve_relevant_context


def test_retrieval_prefers_chunks_matching_question_and_keeps_page_citations():
    pages = [
        {"page_number": 1, "text": "Solar energy comes from sunlight. Photovoltaic cells convert light into electrical energy."},
        {"page_number": 2, "text": "Solar panels are used on rooftops and in solar farms. Batteries store energy for use when sunlight is unavailable."},
        {"page_number": 3, "text": "The water cycle includes evaporation, condensation, and precipitation."},
    ]

    context, page_numbers = retrieve_relevant_context(
        pages, "Where are solar panels used?"
    )

    assert "[Page 2]" in context
    assert 2 in page_numbers
    assert 3 not in page_numbers


def test_retrieval_preserves_page_metadata_for_chunks():
    long_text = "Solar panels convert sunlight into electricity. " * 100
    pages = [
        {"page_number": 1, "text": long_text},
        {"page_number": 2, "text": "Wind turbines generate electricity from wind."},
    ]

    context, page_numbers = retrieve_relevant_context(
        pages, "solar panels electricity", chunk_size=150, overlap=20, top_k=3
    )

    assert "[Page 1]" in context
    assert page_numbers == [1]


def test_retrieval_returns_empty_for_empty_pages():
    assert retrieve_relevant_context([], "anything") == ("", [])


def test_retrieval_validates_chunk_settings():
    try:
        retrieve_relevant_context(
            [{"page_number": 1, "text": "hello"}],
            "hello",
            chunk_size=10,
            overlap=10,
        )
    except ValueError:
        return
    raise AssertionError("Expected invalid overlap to raise ValueError")
