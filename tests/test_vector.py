from app.utils.helpers import stable_collection_name


def test_collection_name_differs_by_url():
    assert stable_collection_name("https://a.example") != stable_collection_name("https://b.example")
