from shoe_recommender.database.load_stats import load_shoe_catalog_stats

from conftest import reset_database, create_mock_shoe_db

def test_load_shoe_catalog_statistics(mock_db_session):
    """
    Verify shoe catalog statistics are loaded correctly.
    """
    reset_database(engine=mock_db_session.get_bind())
    _, shoe_catalog_stats_expected = create_mock_shoe_db(mock_db_session)    
    
    shoe_catalog_stats_actual = load_shoe_catalog_stats(session=mock_db_session)
    assert shoe_catalog_stats_expected == shoe_catalog_stats_actual
