from sync_core.assistant import SyncAssistant


def test_assistant_explains_retrieval_intent():
    assistant = SyncAssistant()
    response = assistant.handle("φέρε μου νερό")
    assert "retrieve water" in response


def test_stop_prevents_new_actions():
    assistant = SyncAssistant()
    assistant.handle("stop")
    response = assistant.handle("bring me my phone")
    assert "stopped" in response.lower()
