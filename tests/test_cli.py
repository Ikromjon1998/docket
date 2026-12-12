from pathlib import Path

import pytest

from docket.cli import main

FIXTURES = Path(__file__).parent / "fixtures"


def test_cli_ingest_prints_file_and_chunk_counts(
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(["ingest", str(FIXTURES)])
    assert capsys.readouterr().out.strip() == "3 files -> 6 chunks"


def test_cli_without_a_command_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as error:
        main([])
    assert error.value.code == 2