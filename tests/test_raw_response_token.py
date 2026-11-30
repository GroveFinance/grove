from app.sync import manager


def test_wrong_or_missing_token_gets_nothing_and_keeps_entry():
    manager.register_download_token(9001, "right-token")
    manager.store_raw_response(9001, '{"accounts": []}')

    assert manager.get_raw_response(9001, "wrong-token") is None
    assert manager.get_raw_response(9001, "") is None
    assert manager.get_raw_response(9001, "right-token") == '{"accounts": []}'


def test_download_is_one_time():
    manager.register_download_token(9002, "t")
    manager.store_raw_response(9002, "data")

    assert manager.get_raw_response(9002, "t") == "data"
    assert manager.get_raw_response(9002, "t") is None


def test_capture_without_token_is_never_downloadable():
    manager.store_raw_response(9003, "data")

    assert manager.get_raw_response(9003, "") is None
    assert manager.get_raw_response(9003, "anything") is None


def test_non_ascii_token_is_rejected_not_an_error():
    manager.register_download_token(9004, "t")
    manager.store_raw_response(9004, "data")

    assert manager.get_raw_response(9004, "é") is None


def test_stale_unused_tokens_are_purged():
    manager.register_download_token(9005, "never-used")
    token, _created = manager._download_tokens[9005]
    manager._download_tokens[9005] = (token, 0.0)  # pretend it's ancient

    manager.store_raw_response(9006, "other")  # triggers cleanup

    assert 9005 not in manager._download_tokens
