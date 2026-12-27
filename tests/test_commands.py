from sync_core.commands import CommandType, parse_command


def test_parses_english_retrieve_request():
    command = parse_command("Bring me my phone")
    assert command.type is CommandType.RETRIEVE_OBJECT
    assert command.target == "phone"


def test_parses_greek_retrieve_request():
    command = parse_command("Φέρε μου το τηλέφωνο")
    assert command.type is CommandType.RETRIEVE_OBJECT
    assert command.target == "phone"


def test_parses_help_request():
    command = parse_command("Χρειάζομαι βοήθεια")
    assert command.type is CommandType.REQUEST_HELP


def test_parses_stop_request():
    command = parse_command("σταμάτα")
    assert command.type is CommandType.STOP


def test_unknown_request_is_safe():
    command = parse_command("Do something complicated")
    assert command.type is CommandType.UNKNOWN
    assert command.confidence < 0.5
