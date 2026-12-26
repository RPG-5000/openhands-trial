import md2csv


def run_cli(tmp_path, capsys, markdown):
    path = tmp_path / "table.md"
    path.write_text(markdown, encoding="utf-8")
    exit_code = md2csv.main([str(path)])
    captured = capsys.readouterr()
    return exit_code, captured.out


def test_plain_table(tmp_path, capsys):
    markdown = (
        "Some intro text.\n\n"
        "| Name | Age |\n"
        "| --- | --- |\n"
        "| Alice | 30 |\n"
        "| Bob | 25 |\n"
    )
    exit_code, out = run_cli(tmp_path, capsys, markdown)

    assert exit_code == 0
    assert out == "Name,Age\nAlice,30\nBob,25\n"


def test_cells_with_extra_whitespace(tmp_path, capsys):
    markdown = (
        "|   Name   |      City      |\n"
        "|:---|:---:|\n"
        "|  Alice   |   Berlin    |\n"
    )
    exit_code, out = run_cli(tmp_path, capsys, markdown)

    assert exit_code == 0
    assert out == "Name,City\nAlice,Berlin\n"


def test_cells_with_commas_and_quotes(tmp_path, capsys):
    markdown = (
        "| Name | Note |\n"
        "| --- | --- |\n"
        '| Alice | says "hi", then leaves |\n'
        "| Bob | plain |\n"
    )
    exit_code, out = run_cli(tmp_path, capsys, markdown)

    assert exit_code == 0
    assert out == 'Name,Note\nAlice,"says ""hi"", then leaves"\nBob,plain\n'


def test_header_only_without_data_rows(tmp_path, capsys):
    markdown = "| Name | Age |\n| --- | --- |\n"
    exit_code, out = run_cli(tmp_path, capsys, markdown)

    assert exit_code == 0
    assert out == "Name,Age\n"


def test_only_first_table_is_converted(tmp_path, capsys):
    markdown = (
        "| A | B |\n"
        "| --- | --- |\n"
        "| 1 | 2 |\n\n"
        "| C | D |\n"
        "| --- | --- |\n"
        "| 3 | 4 |\n"
    )
    exit_code, out = run_cli(tmp_path, capsys, markdown)

    assert exit_code == 0
    assert out == "A,B\n1,2\n"


def test_missing_table_reports_error(tmp_path, capsys):
    exit_code, out = run_cli(tmp_path, capsys, "no table here\n")

    assert exit_code == 1
    assert out == ""
