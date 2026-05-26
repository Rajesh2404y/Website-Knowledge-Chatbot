from app.services.cleaner_service import CleanerService


def test_cleaner_normalizes_whitespace_and_removes_empty_lines():
    text = "  Hello   world\n\n\nPrivacy Policy\n\nThis   is useful.  "

    cleaned = CleanerService().clean(text)

    assert cleaned == "Hello world\nThis is useful."
