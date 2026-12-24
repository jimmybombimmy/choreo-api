from unittest.mock import Mock, call
from uuid import UUID

from app.models.users import User
from app.services.users import fetch_user_by_id, list_users
from test.unit.api.v1.users.mocks import users_model_return


def test_list_users_executes_page_and_count_queries(monkeypatch, session_mock):
    page_statement = object()
    count_statement = object()
    build_page_query = Mock(return_value=page_statement)
    build_count_query = Mock(return_value=count_statement)
    execute = Mock(side_effect=[users_model_return, [len(users_model_return)]])

    monkeypatch.setattr(
        "app.services.users.build_get_all_entries_query", build_page_query
    )
    monkeypatch.setattr(
        "app.services.users.get_entries_total_count_query", build_count_query
    )
    monkeypatch.setattr("app.services.users.execute_statement", execute)

    entries, total_count = list_users(
        session_mock, offset=0, limit=50, filter="created_at", order="asc"
    )

    assert entries == users_model_return
    assert total_count == len(users_model_return)
    build_page_query.assert_called_once_with(User, 0, 50, "created_at", "asc")
    build_count_query.assert_called_once_with(User)
    assert execute.call_args_list == [
        call(session_mock, page_statement),
        call(session_mock, count_statement),
    ]


def test_fetch_user_by_id_delegates_to_generic_lookup(monkeypatch, session_mock):
    user_id = UUID("852eac54-4d78-4f97-b311-6218d9ad1210")
    lookup = Mock(return_value=users_model_return[0])
    monkeypatch.setattr("app.services.users.get_entry_by_id", lookup)

    user = fetch_user_by_id(user_id, session_mock)

    assert user is users_model_return[0]
    lookup.assert_called_once_with(user_id, User, session_mock)
