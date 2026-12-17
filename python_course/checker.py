"""
checker.py - runs the exercise checks at the bottom of every lesson file.

You never need to run this file directly. Each lesson ends with:

    if __name__ == "__main__":
        from checker import run
        run(__file__, _tests())

so running a lesson file (the VS Code play button, or `python 01_names_and_objects.py`)
runs its checks and prints a report.
"""

import os


def run(filename, tests):
    lesson = os.path.basename(filename)
    print("=" * 60)
    print(f"Checking {lesson}")
    print("=" * 60)

    passed = 0
    for name, test in tests:
        try:
            ok = test()
            if ok is None:
                ok = True          # a test that finished without failing an assert
        except NotImplementedError:
            print(f"  [ TODO ] {name}")
            continue
        except AssertionError as e:
            ok = False
            if str(e):
                name = f"{name}  ({e})"
        except Exception as e:     # your code crashed - show the error
            print(f"  [ERROR ] {name}  -> {type(e).__name__}: {e}")
            continue

        if ok:
            passed += 1
            print(f"  [ PASS ] {name}")
        else:
            print(f"  [ FAIL ] {name}")

    print("-" * 60)
    print(f"  {passed}/{len(tests)} passed")
    if passed == len(tests):
        print("  All done. Move on to the next lesson!")
    print()
    return passed, len(tests)
