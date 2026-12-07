'''
Test functions for my learning. Nothing valuable.
'''
from learning import some_function
import pytest

@pytest.fixture
def setup_data():
    # Setup code here
    data = {"key": "value"}
    yield data
    # Teardown code here
    data.clear()

def test_some_function():
    assert some_function(15) == 15**2

def test_divide():
    with pytest.raises(ZeroDivisionError, match="division by zero"):
        1 / 0