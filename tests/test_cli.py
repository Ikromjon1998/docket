from pathlib import Path

import pytest

from docket.cli import main

FIXTURES = Path(__file__).parent / "fixtures"


def test_cli_ingest_prints_file_and_chunk_counts(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(["ingest", str(FIXTURES)])
    assert capsys.readouterr().out.strip() == "3 files -> 6 chunks"


def test_cli_ingest_counts_come_from_the_folder(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # "hello" is 1 chunk; 1000 characters at size 800, overlap 200 are 2.
    (tmp_path / "short.md").write_text("hello", encoding="utf-8")
    (tmp_path / "long.md").write_text("x" * 1000, encoding="utf-8")
    main(["ingest", str(tmp_path)])
    assert capsys.readouterr().out.strip() == "2 files -> 3 chunks"


def test_cli_without_a_command_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as error:
        main([])
    assert error.value.code == 2
