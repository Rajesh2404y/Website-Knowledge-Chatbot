from app.services.cleaner_service import CleanerService


def test_readable_text_can_be_cleaned_from_basic_html_shape():
    raw = "\n\nWelcome\n\n\nThis page explains the product.\n"

    assert CleanerService().clean(raw) == "Welcome\nThis page explains the product."
