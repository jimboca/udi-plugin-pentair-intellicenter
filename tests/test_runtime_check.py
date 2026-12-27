from runtime_check import MIN_PYTHON, python_version_notice, python_version_ok


def test_python_version_ok_on_current_interpreter():
    # Test logic only — does not assert host must be 3.12+
    assert python_version_ok() == (__import__('sys').version_info >= MIN_PYTHON)


def test_python_version_notice_contains_required():
    msg = python_version_notice()
    assert '3.12' in msg
    assert 'Python' in msg
