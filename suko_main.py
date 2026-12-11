import warnings

from blife.api import add_task_in_blife, add_file_on_disk, attach_file_to_task
from config import SUKO_DIR, settings
from suko_check.check import get_result_from_suko, save_to_excel

warnings.filterwarnings("ignore", category=UserWarning, module="vertica_python")


from datetime import date, timedelta

from logger import logger
from utils import clear_suko_directory

today = date.today()
yesterday = today - timedelta(days=1)

pd_data = get_result_from_suko()
if pd_data is not None:
    try:
        SUKO_DIR.mkdir(parents=True, exist_ok=True)

        filename = "SUKO_DIFF_" + today.strftime("%Y%m%d") + ".xlsx"
        file_path = SUKO_DIR / filename

        save_to_excel(pd_data, file_path)

        task_id = add_task_in_blife(
            title=f"Сверка СУКО за {today}",
            description="",
            responsible_id=settings.blife.a2_responsible_id,
        )
        file_id = add_file_on_disk(file_path)

        attach_file_to_task(task_id, file_id)
    finally:
        clear_suko_directory()
else:
    logger.info("Запрос не вернул данные")
