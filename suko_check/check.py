from datetime import date
from pathlib import Path

import pandas as pd
import vertica_python
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

from config import settings, SUKO_DIR
from logger import logger

SUKO_DIFF_SQL = """
select DM_DATE, ACCOUNT_NUMBER, COLUMN_NAME, MART_VALUE, SUKO_VALUE, CUSTOMER_NAME 
from sandbox.SUKO_DIFF_DEPOSITS_CURRENT_ACCOUNTS
where DM_DATE <= %s
    and COLUMN_NAME is not null
    and DM_DATE not between '2026-07-01' and '2026-07-03'
    and LOAD_DATE = (select max(LOAD_DATE) from sandbox.SUKO_DIFF_DEPOSITS_CURRENT_ACCOUNTS)
ORDER BY COLUMN_NAME;
"""


COLUMN_NAMES = {
    "DM_DATE": "Дата среза витрины",
    "ACCOUNT_NUMBER": "Номер счёта",
    "COLUMN_NAME": "Наименование поля сравнения",
    "MART_VALUE": "Значение в витрине",
    "SUKO_VALUE": "Значение в СУКО",
    "CUSTOMER_NAME": "Наименование клиента",
}


def get_result_from_suko():
    today = date.today()
    logger.info("Запускается запрос SUKO за %s", today)

    with vertica_python.connect(**settings.db.conn_info) as conn:
        cursor = conn.cursor()
        cursor.execute(SUKO_DIFF_SQL, (today,))

        rows = cursor.fetchall()
        columns = [col.name for col in cursor.description]

        return pd.DataFrame(rows, columns=columns)


def save_to_excel(df: pd.DataFrame, path: Path) -> None:
    df = df.map(lambda v: ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v)
    df = df.rename(columns=COLUMN_NAMES)

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="SUKO_DIFF", index=False)
        ws = writer.sheets["SUKO_DIFF"]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(width + 2, 60)

    logger.info("Сохранено %s строк в %s", len(df), path)


if __name__ == "__main__":
    today = date.today()
    SUKO_DIR.mkdir(parents=True, exist_ok=True)
    pd_data = get_result_from_suko()
    filename = "SUKO_DIFF_" + today.strftime("%Y%m%d") + ".xlsx"
    file_path = SUKO_DIR / filename

    save_to_excel(pd_data, file_path)
