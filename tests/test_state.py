from core.state import create_initial_state


def test_create_initial_state():
    topic = 'Искусственный интеллект в образовании'

    state = create_initial_state(topic)

    assert state['topic'] == topic
    assert state['plan'] is None
    assert state['search_results'] == []
    assert state['documents'] == []
    assert state['analyses'] == []
    assert state['verification'] is None
    assert state['report'] == ''
    assert state['evaluation'] is None
    assert state['iteration_count'] == 0
    assert state['analyzed_documents'] == []
