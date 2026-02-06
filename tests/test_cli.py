import sys
from pathlib import Path

from beavers_choice import cli


def test_cli_init_db(tmp_path: Path, capsys):
    db_path = tmp_path / "cli.db"
    sys.argv = ["beavers-choice", "init-db", "--db-path", str(db_path)]
    cli.main()
    captured = capsys.readouterr()
    assert db_path.exists()
    assert "Database initialized" in captured.out
