"""Тестіленетін жүйені (System Under Test) sut/ папкасына жүктейді.

GitHub-тағы ашық жобаны алып, нақты коммитті бекітеміз,
сонда тесттер барлығында кодтың бір нұсқасында іске қосылады.

Іске қосу:  python setup_sut.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "https://github.com/Nirob-Barman/Library-Management-System.git"
COMMIT = "bf9cbb94d82dd07eec59ac2d569d6d8661f2a864"
TARGET = Path(__file__).parent / "sut"


def run(*args):
    print("$", " ".join(args))
    subprocess.run(args, check=True)


def main():
    if (TARGET / "manage.py").exists():
        print("sut/ папкасы бар, қайта жүктеудің қажеті жоқ.")
        return
    if TARGET.exists():
        shutil.rmtree(TARGET)
    run("git", "clone", "--quiet", REPO, str(TARGET))
    run("git", "-C", str(TARGET), "checkout", "--quiet", COMMIT)
    print("Дайын: тестіленетін жүйе sut/ папкасында.")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        sys.exit("git табылмады. Git орнатыңыз: https://git-scm.com/downloads")
