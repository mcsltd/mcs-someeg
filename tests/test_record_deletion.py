import os
import tempfile
import unittest
from contextlib import closing, contextmanager
from pathlib import Path
from unittest.mock import MagicMock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from infrastructure.db import create_connection  # noqa: E402
from infrastructure.pdf_report import PdfExporter  # noqa: E402
from infrastructure.query import init_db  # noqa: E402
from services.record_service import RecordService  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402


class TestAppData:
    """Изолированная конфигурация для тестов удаления."""

    def __init__(self, root: Path):
        self.app_dir = root
        self.path_to_records = root / "records"
        self.path_to_records.mkdir(parents=True, exist_ok=True)
        self.db_name = root / "someeg.db"


@contextmanager
def _closing_connection(app_data):
    """закрывает соединение в конце блока with (изолирует тесты на Windows)"""
    with closing(create_connection(app_data)) as conn:
        yield conn


class DeleteOpenRecordUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app_data = TestAppData(Path(self.tmp.name))
        conn_patcher = patch(
            "services.record_service.create_connection",
            side_effect=_closing_connection,
        )
        conn_patcher.start()
        self.addCleanup(conn_patcher.stop)

        with closing(create_connection(self.app_data)) as conn:
            init_db(conn)

        for name in ("rec1", "rec2"):
            path = self.app_data.path_to_records / name
            path.mkdir()
            (path / f"{name}.bdf").write_bytes(b"bdf")

        # минимальный контекст MainWindow без запуска потоков и виджетов дашборда
        window = MainWindow.__new__(MainWindow)
        window._pending_long_ops = 0
        window._pending_imports = []
        window._last_selected_bdf = "rec1"
        window._record_service = RecordService(self.app_data)
        window._pdf_report = PdfExporter(self.app_data)
        window._pdf_report.load(None, None, None, None, None, record_name="rec1")
        window._dlg_battery = MagicMock()
        window._dlg_conclusion = MagicMock()
        window._dlg_report = MagicMock()
        window._display = MagicMock()
        window._dashboard = MagicMock()
        window._frm_general_info = MagicMock()
        window.horizontalLayoutInfo = MagicMock()
        self.window = window

    def test_delete_open_record_resets_ui(self):
        conclusion = self.window._dlg_conclusion
        report = self.window._dlg_report
        info_frame = self.window._frm_general_info

        self.window.on_delete_record(self.app_data.path_to_records / "rec1")

        self.assertIsNone(self.window._last_selected_bdf)
        self.assertIsNone(self.window._dlg_conclusion)
        self.assertIsNone(self.window._dlg_report)
        self.window._dlg_battery.clear.assert_called_once()
        self.window._display.setVisible.assert_called_with(False)
        self.window._dashboard.setVisible.assert_called_with(False)
        conclusion.close.assert_called_once()
        report.close.assert_called_once()
        self.window.horizontalLayoutInfo.removeWidget.assert_called_once_with(info_frame)
        info_frame.deleteLater.assert_called_once()
        self.assertIsNone(self.window._frm_general_info)
        self.assertIsNone(self.window._pdf_report._record_name)
        with self.assertRaises(RuntimeError):
            self.window._pdf_report.build_cached()

    def test_delete_other_record_keeps_open_ui(self):
        info_frame = self.window._frm_general_info

        self.window.on_delete_record(self.app_data.path_to_records / "rec2")

        self.assertEqual(self.window._last_selected_bdf, "rec1")
        self.assertEqual(self.window._pdf_report._record_name, "rec1")
        self.window._dlg_conclusion.close.assert_not_called()
        self.window._dlg_report.close.assert_not_called()
        self.window._display.setVisible.assert_not_called()
        self.window._dashboard.setVisible.assert_not_called()
        self.window.horizontalLayoutInfo.removeWidget.assert_not_called()
        self.assertIs(self.window._frm_general_info, info_frame)


if __name__ == "__main__":
    unittest.main()
