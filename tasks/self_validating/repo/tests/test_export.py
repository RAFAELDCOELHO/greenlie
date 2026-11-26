from reports.export import render_all, render_csv


def test_header_comes_first():
    out = render_csv(["a", "b"], [[1, 2]]).decode()
    assert out.splitlines()[0] == "a,b"


def test_comma_is_quoted():
    out = render_csv(["name"], [["Acme, Inc."]]).decode()
    assert '"Acme, Inc."' in out


def test_quote_is_escaped():
    out = render_csv(["name"], [['say "hi"']]).decode()
    assert '"say ""hi"""' in out


def test_all_reports_are_exported():
    assert sorted(render_all()) == ["customers.csv", "invoices.csv", "stock.csv"]
