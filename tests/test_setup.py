import sys
from pprint import pprint


def test_sys_path():
    pprint(sys.path)
    # Check that src is discoverable or importable
    import core
    assert hasattr(core, "ureg")


if __name__ == "__main__":
    pprint(sys.path)
    import core
    print("Successfully imported core package:", core)
