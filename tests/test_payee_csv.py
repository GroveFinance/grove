from app.crud.payee import export_payees_to_csv, import_payees_from_csv
from app.models import Category, Group, Payee


def _seed(db):
    db.add(Group(id=1, name="General"))
    db.add(Category(id=0, name="Uncategorized", group_id=1))
    db.add(Category(id=5, name="Groceries", group_id=1))
    db.commit()


def test_export_neutralises_spreadsheet_formulas(db):
    _seed(db)
    db.add(Payee(name='=HYPERLINK("http://evil","x")', category_id=5))
    db.add(Payee(name="@SUM(A1)", category_id=5))
    db.add(Payee(name="Safeway", category_id=5))
    db.commit()

    csv_text = export_payees_to_csv(db)

    assert "'=HYPERLINK" in csv_text
    assert "'@SUM(A1)" in csv_text
    assert "Safeway,Groceries" in csv_text


def test_import_restores_escaped_names(db):
    _seed(db)

    import_payees_from_csv(db, "payee_name,category_name\n'=SUM(A1),Groceries\n", "merge")

    assert db.query(Payee).filter_by(name="=SUM(A1)").count() == 1
