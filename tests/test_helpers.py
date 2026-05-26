from app.utils.helpers import source_id, stable_collection_name


def test_stable_collection_name_is_repeatable():
    url = "https://example.com/docs?page=1"

    assert stable_collection_name(url) == stable_collection_name(url)
    assert stable_collection_name(url).startswith("site_example_com_")


def test_source_id_is_repeatable():
    assert source_id("https://example.com", 3) == source_id("https://example.com", 3)
