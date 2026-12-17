import html
import io
import logging
import os
import re
from pathlib import Path

import numpy as np

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import PercentFormatter

from datetime import datetime, timedelta

from PySide6.QtWidgets import QFileDialog, QMessageBox
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)

from config import AppData
from domain.hrv import EcgAnalysisResult
from domain.models import Patient, RecordInfo
from domain.respiratory import RespAnalysisResult
from utils.sleep_metrics import (
    get_general_sleep_metrics, get_stage_metrics, format_clock_time,
)

logger = logging.getLogger(__name__)

STAGE_Y = {
    "WAKE": 4, "REM": 3, "N1": 2, "N2": 1, "N3": 0,
}

STAGE_COLOR = {
    "WAKE": "#FFFF00", "REM": "#FF0000", "N1": "#00FF00", "N2": "#00FF00", "N3": "#00FF00",
}

from utils.sleep_metrics import get_total_sleep_time, get_sleep_efficiency, get_stage_total_time, to_hhmmss

matplotlib.use("Agg")

CONCLUSION_FILENAME = "conclusion.txt"
PDF_REPORT_FILENAME = "report.pdf"


class PdfExporter:

    def __init__(self, app_data: AppData):
        self._resp_analyse = None
        self._ecg_analyse: EcgAnalysisResult | None = None
        self.filename = None
        self._app_data = app_data

        self._patient: Patient | None = None
        self._record_info: RecordInfo | None = None
        self._sleep_stage: dict | None = None
        self._record_name: str | None = None

        self._logo_path = Path(__file__).resolve().parent.parent / "resources" / "images" / "logo.png"

        self.font_regular = "Helvetica"
        self.font_bold = "Helvetica-Bold"
        self.font_conclusion = "Helvetica"
        self._register_fonts()

        self.style_company = ParagraphStyle(
            "Company", fontName=self.font_bold, fontSize=20, leading=24, textColor=colors.HexColor("#003399"),
            alignment=0, spaceAfter=2,
        )
        self.style_small = ParagraphStyle(
            "Small", fontName=self.font_regular, fontSize=8, leading=10, textColor=colors.black,
        )
        self.style_field_label = ParagraphStyle(
            "FieldLabel", fontName=self.font_bold, fontSize=10, leading=13, textColor=colors.black,
        )
        self.style_field_value = ParagraphStyle(
            "FieldValue", fontName=self.font_regular, fontSize=10, leading=13, textColor=colors.black,
        )
        self.style_title = ParagraphStyle(
            "Title", fontName=self.font_bold, fontSize=15, leading=18, textColor=colors.black,
            alignment=TA_LEFT, spaceBefore=2, spaceAfter=6,
        )
        self.style_conclusion = ParagraphStyle(
            "ConclusionText", fontName=self.font_conclusion, fontSize=10, leading=14, textColor=colors.black,
            alignment=TA_LEFT, spaceAfter=4,
        )

    def _register_fonts(self) -> None:
        """Регистрирует шрифт с поддержкой кириллицы для блока заключения."""
        candidates = [
            (Path(r"C:\Windows\Fonts\arial.ttf"), Path(r"C:\Windows\Fonts\arialbd.ttf"), "PdfArial", "PdfArial-Bold"),
            (Path(r"C:\Windows\Fonts\DejaVuSans.ttf"), Path(r"C:\Windows\Fonts\DejaVuSans-Bold.ttf"), "PdfDejaVu", "PdfDejaVu-Bold"),
            (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), "PdfDejaVu", "PdfDejaVu-Bold"),
        ]
        for regular_path, bold_path, regular_name, bold_name in candidates:
            if not regular_path.exists():
                continue
            try:
                if regular_name not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(regular_name, str(regular_path)))
                if bold_path.exists() and bold_name not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(bold_name, str(bold_path)))
                    # keep existing report fonts as-is; use unicode font for conclusion
                self.font_conclusion = regular_name
                logger.debug("Шрифт для заключения зарегистрирован: %s", regular_path)
                return
            except Exception as err:
                logger.warning("Не удалось зарегистрировать шрифт %s: %s", regular_path, err)

        logger.warning("Unicode-шрифт для заключения не найден, используется Helvetica")

    def _header(self) -> list:
        """Верхняя часть: название компании слева, эмблема справа."""
        company_block = [
            Paragraph("Medical", self.style_company),
            Paragraph("Computer", self.style_company),
            Paragraph("System", self.style_company),
        ]

        if self._logo_path.exists():
            logo = Image(str(self._logo_path), width=30 * mm, height=30 * mm)
            logo.hAlign = "RIGHT"
            logo_block = [logo]
        else:
            logo_block = [Spacer(1, 1)]

        header_table = Table([[company_block, logo_block]], colWidths=[110 * mm, 60 * mm],)
        header_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN",  (1, 0), (1, 0),  "RIGHT"),
            ("LEFTPADDING",  (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING",   (0, 0), (-1, -1), 0), ("BOTTOMPADDING",(0, 0), (-1, -1), 0),
        ]))

        return [
            header_table,
            Spacer(1, 4 * mm),
            Paragraph("email: ...", self.style_small),
            Paragraph("website: mks@mks.ru", self.style_small),
            Spacer(1, 6 * mm),
        ]

    def _patient_box(self) -> Table:
        """Прямоугольник с полями ФИО / Дата рождения / Пол."""
        patient = self._patient
        print(f"{patient=}")

        name = "Неизвестно" if patient.name is None else patient.name
        sex = "Неуказан" if patient.gender is None else patient.gender
        birthday = "Неуказано" if str(patient.birthday) is None else str(patient.birthday)

        rows = [
            [
                Paragraph("Name:", self.style_field_label), Paragraph(name, self.style_field_value),
            ],
            [
                Paragraph("Birthday:", self.style_field_label), Paragraph(birthday, self.style_field_value),
            ],
            [
                Paragraph("Sex:", self.style_field_label), Paragraph(sex, self.style_field_value),
            ],
        ]

        table = Table(rows, colWidths=[50 * mm, 120 * mm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1.0, colors.HexColor("#003399")),
            ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#B0C4DE")),
            ("LINEAFTER", (0, 0), (0, -1), 0.4, colors.HexColor("#B0C4DE")),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E6EEF7")),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return table

    def _build_metric_table(self, rows: list[tuple[str, str]]) -> Table:
        """Строит одну таблицу метрик (2 колонки) с единым стилем."""
        if not rows:
            rows = [("-", "-")]
        data = [[Paragraph(a, self.style_field_label),
                 Paragraph(b, self.style_field_value)] for a, b in rows]

        table = Table(data, colWidths=[50 * mm, 40 * mm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1.0, colors.HexColor("#003399")),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B0C4DE")),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E6EEF7")),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
            ("TOPPADDING",    (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ]))
        return table

    def _build_hr_metric_table(self) -> Table:
        """Строит таблицу метрик ЧСС: метрика, значение, астрономическое время."""
        analysis = self._ecg_analyse
        start = self._record_info.start_time if self._record_info else None

        def clock(seconds: float) -> str:
            if start is None or seconds is None or not np.isfinite(seconds):
                return "n/a"
            return format_clock_time(start, float(seconds))

        rows = [
            ("Metric", "Value", "Time"),
            ("Longest Asystole [s]", f"{analysis.max_asystole_sec.value}",
             clock(analysis.max_asystole_sec.time)),
            ("Max HR [bpm]", f"{analysis.max_hr.value}", clock(analysis.max_hr.time)),
            ("Min HR [bpm]", f"{analysis.min_hr.value}", clock(analysis.min_hr.time)),
            ("Average HR [bpm]", f"{analysis.avg_hr}", "–"),
            ("Std. deviation [bpm]", f"{analysis.std_deviation_hr}", "–"),
        ]
        data = [
            [
                Paragraph(a, self.style_field_label),
                Paragraph(b, self.style_field_value),
                Paragraph(c, self.style_field_value),
            ]
            for a, b, c in rows
        ]

        table = Table(data, colWidths=[44 * mm, 20 * mm, 26 * mm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1.0, colors.HexColor("#003399")),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B0C4DE")),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E6EEF7")),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.HexColor("#003399")),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ]))
        return table

    def _load_conclusion_text(self) -> str | None:
        """Читает текст заключения для текущей записи."""
        if not self._record_name:
            return None

        path = self._app_data.path_to_records / self._record_name / CONCLUSION_FILENAME
        if not path.is_file():
            return None

        try:
            text = path.read_text(encoding="utf-8")
        except OSError as err:
            logger.warning("Не удалось прочитать заключение %s: %s", path, err)
            return None

        if not text.strip():
            return None
        return text

    def _block_conclusion(self) -> list:
        """Добавляет заключение на отдельную страницу при наличии conclusion.txt."""
        text = self._load_conclusion_text()
        if text is None:
            return []

        story: list = [PageBreak(), Paragraph("Conclusion", self.style_title)]
        for line in text.splitlines():
            if line.strip():
                story.append(Paragraph(html.escape(line).replace("  ", "&nbsp;&nbsp;"), self.style_conclusion))
            else:
                story.append(Spacer(1, 4 * mm))
        return story

    def _empty_plot(self, message: str) -> Image:
        fig, ax = plt.subplots(figsize=(9, 2.0), dpi=150)
        ax.text(0.5, 0.5, message, ha="center", va="center",
                transform=ax.transAxes, fontsize=10, color="#888")
        ax.set_xticks([])
        ax.set_yticks([])
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)
        return Image(buf, width=170 * mm, height=45 * mm)

    def _build_sleep_stage_plot(
            self, stages: dict, start_datetime: datetime | None = None, epoch_sec: float = 30.0,
    ):
        """
        Строит гипнограмму-столбик из словаря стадий.

        :param stages: {'WAKE': [(start_sec, end_sec), ...], 'N1': [...], ...}
        :param start_datetime: реальное время начала записи (datetime).
                               Если None — ось X будет в формате 'HH:MM' от начала записи.
        :param epoch_sec: разрешение эпохи (30 секунд — стандарт AASM).
        """

        all_times = []
        for intervals in stages.values():
            for start, end in intervals:
                all_times.append(start)
                all_times.append(end)

        if not all_times:
            return self._empty_plot("No sleep stage data")

        total_sec = max(all_times)
        if total_sec <= 0:
            return self._empty_plot("Empty recording")

        if start_datetime is not None:
            def sec_to_x(sec: float) -> datetime:
                return start_datetime + timedelta(seconds=float(sec))

            use_datetime_axis = True
        else:
            def sec_to_x(sec: float) -> float:
                return float(sec) / 3600.0

            use_datetime_axis = False

        fig, ax = plt.subplots(figsize=(9, 2.4), dpi=150)

        for stage_name, intervals in stages.items():
            if stage_name not in STAGE_Y or not intervals:
                continue

            level = STAGE_Y[stage_name]
            color = STAGE_COLOR[stage_name]

            lefts = []
            widths = []
            for start, end in intervals:
                x0 = sec_to_x(start)
                x1 = sec_to_x(end)

                if use_datetime_axis:
                    left = x0
                    width = (x1 - x0).total_seconds() / 86400.0  # дни
                else:
                    left = x0
                    width = x1 - x0  # часы

                lefts.append(left)
                widths.append(width)

            ax.bar(
                lefts,
                [level + 0.4] * len(lefts),  # высота столбца
                width=widths,
                bottom=-0.4,  # нижний край столбца
                align="edge",
                color=color,
                edgecolor="#333",
                linewidth=0.4,
            )

        ax.set_yticks([0, 1, 2, 3, 4])
        ax.set_yticklabels(["N3", "N2", "N1", "REM", "Wake"], fontsize=8)
        ax.set_ylim(-0.5, 4.5)

        x_start = sec_to_x(0)
        x_end = sec_to_x(total_sec)

        if use_datetime_axis:
            ax.set_xlim(x_start, x_end)
            ax.xaxis.set_major_locator(mdates.HourLocator(interval=1))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        else:
            ax.set_xlim(0, x_end)
            ticks = np.arange(0, x_end + 0.5, 1.0)
            ax.set_xticks(ticks)
            ax.set_xticklabels(
                [f"{int(h):02d}:{int(round((h - int(h)) * 60)):02d}" for h in ticks],
                fontsize=8,
            )

        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.grid(axis="y", linestyle=":", alpha=0.3)

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)

        return Image(buf, width=170 * mm, height=45 * mm)

    def _build_hr_histogram(self, height: float | None = None) -> Image:
        """Гистограмма распределения ЧСС."""
        if self._ecg_analyse is None or self._ecg_analyse.heart_rate is None:
            return self._empty_plot("No heart rate data")

        values = np.asarray(self._ecg_analyse.heart_rate, dtype=float)
        values = values[np.isfinite(values)]
        if values.size == 0:
            return self._empty_plot("No heart rate data")

        target_width = 77 * mm
        target_height = height if height is not None else 22 * mm
        fig, ax = plt.subplots(figsize=(9, 9 * target_height / target_width), dpi=300)
        counts, bin_edges = np.histogram(values, bins=20)
        percentages = counts / counts.sum() * 100.0
        centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        ax.bar(
            centers,
            percentages,
            width=np.diff(bin_edges) * 0.8,
            color="#003399",
            edgecolor="#333",
            linewidth=1,
        )
        ax.set_xlabel("Heart rate [bpm]", fontdict={"size":14})
        ax.set_ylabel("Samples [%]", fontdict={"size":14})
        ax.tick_params(axis="both", labelsize=14)
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        ax.set_axisbelow(True)
        ax.grid(axis="y", linestyle="-", color="#B0C4DE", linewidth=0.5, alpha=0.7)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_ylim([0.0, 100.0])
        
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)

        return Image(buf, width=target_width, height=target_height)


    def _build_resp_metric_table(self) -> Table:
        """Строит таблицу метрик для анализа дыхания: метрика, значение, астрономическое время."""
        analysis: RespAnalysisResult = self._resp_analyse
        start = self._record_info.start_time if self._record_info else None

        def clock(seconds: float) -> str:
            if start is None or seconds is None or not np.isfinite(seconds):
                return "n/a"
            return format_clock_time(start, float(seconds))

        rows = [
            ("Metric", "Value", "Time"),
            ("Max Respiratory Rate [bpm]", f"{analysis.max_resp_rate.value}", clock(analysis.max_resp_rate.time)),
            ("Min Respiratory Rate [bpm]", f"{analysis.min_resp_rate.value}", clock(analysis.min_resp_rate.time)),
            ("Average Respiratory Rate [bpm]", f"{analysis.avg_resp_rate}", "–"),
        ]
        data = [
            [
                Paragraph(a, self.style_field_label),
                Paragraph(b, self.style_field_value),
                Paragraph(c, self.style_field_value),
            ]
            for a, b, c in rows
        ]

        table = Table(data, colWidths=[44 * mm, 20 * mm, 26 * mm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1.0, colors.HexColor("#003399")),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B0C4DE")),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E6EEF7")),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.HexColor("#003399")),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ]))
        return table

    def _block_respiratory_analyse(self) -> list:
        resp_block = [
            Spacer(0, 5 * mm),
            Paragraph("Respiratory Analysis", self.style_title),
            Spacer(0, 2 * mm),
            Paragraph(f"Channel: {self._resp_analyse.channel_label}", self.style_small),
            Spacer(0, 2 * mm),
        ]

        metrics = self._build_resp_metric_table()
        resp_block.append(metrics)

        return resp_block

    def _block_hr_analyse(self) -> list:
        """ блок анализа вариабельности ритма """
        hr_block = [
            Spacer(0, 5 * mm),
            Paragraph("Heart Rate", self.style_title),
            Spacer(0, 2 * mm),
            Paragraph(f"Channel: {self._ecg_analyse.channel_label}", self.style_small),
            Spacer(0, 2 * mm),
        ]

        if self._ecg_analyse is None:
            hr_block.append(self._empty_plot("No ECG data"))
            return hr_block

        left_table = self._build_hr_metric_table()
        _, table_height = left_table.wrap(90 * mm, 1000 * mm)
        hr_histogram = self._build_hr_histogram(height=table_height)

        wrapper = Table(
            [[left_table, "", hr_histogram]],
            colWidths=[90 * mm, 3 * mm, 77 * mm],
        )
        wrapper.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))

        hr_block.append(wrapper)

        return hr_block

    def _block_sleep_stages(self) -> list:
        stages: dict = self._sleep_stage or {}

        if "channels" in self._sleep_stage:
            stages.pop("channels")

        left_metrics = get_general_sleep_metrics(stages)
        right_metrics = get_stage_metrics(stages)
        left_table = self._build_metric_table(left_metrics)
        right_table = self._build_metric_table(right_metrics)
        sleep_stage_plot = self._build_sleep_stage_plot(stages)

        wrapper = Table([[left_table, right_table]], colWidths=[90 * mm, 90 * mm])
        wrapper.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ]))
        stage_block = [
            Spacer(0, 5 * mm),
            Paragraph("Sleep Stages", self.style_title),
            wrapper,
            Spacer(1, 4 * mm),
            sleep_stage_plot
        ]

        return stage_block

    def load(
            self,
            patient: Patient, record_info: RecordInfo,
            sleep_stage: dict,
            ecg_analyse: EcgAnalysisResult | None,
            resp_analyse: RespAnalysisResult | None,
            record_name: str | None = None):
        self._patient = patient
        self._record_info = record_info
        self._sleep_stage = sleep_stage
        self._ecg_analyse = ecg_analyse
        self._resp_analyse = resp_analyse
        self._record_name = record_name

    @property
    def report_path(self) -> Path | None:
        """ путь к кэшу отчёта текущей записи """
        if not self._record_name:
            return None
        return self._app_data.path_to_records / self._record_name / PDF_REPORT_FILENAME

    def build(self, path: str | Path) -> Path:
        """ строит pdf-отчёт по указанному пути """
        if self._patient is None:
            raise RuntimeError("Данные пациента не загружены")

        path = Path(path)

        doc = SimpleDocTemplate(
            str(path),
            pagesize=A4,
            leftMargin=20 * mm, rightMargin=20 * mm,
            topMargin=20 * mm, bottomMargin=20 * mm,
            title="Medical Computer System Report",
        )

        story = []
        story.extend(self._header())
        story.append(self._patient_box())
        story.extend(self._block_sleep_stages())
        story.extend(self._block_hr_analyse())
        story.extend(self._block_respiratory_analyse())
        story.extend(self._block_conclusion())

        doc.build(story)
        logger.debug("Отчёт сформирован: %s", path)
        return path

    def build_cached(self) -> Path:
        """ строит отчёт в кэш текущей записи (атомарная замена файла) """
        target = self.report_path
        if target is None:
            raise RuntimeError("Запись не выбрана")

        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_name(f"{target.name}.tmp")

        try:
            self.build(tmp)
            tmp.replace(target)
        finally:
            if tmp.exists():
                tmp.unlink(missing_ok=True)

        return target

    def export(self):
        if self._patient is None:
            return

        safe_name = re.sub(r'[\\/:*?"<>|]+', "_", self._patient.name).strip() or "patient"
        suggested = f"report_{safe_name}.pdf"

        filename, _ = QFileDialog.getSaveFileName(
            None,
            "Сохранить отчёт",
            suggested,
            "PDF (*.pdf);;Все файлы (*)",
        )

        if not filename:  # нажали «Отмена» или закрыли диалог
            return

        # --- гарантируем расширение .pdf ---
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        try:
            self.build(filename)
        except Exception as e:
            logger.exception("Не удалось сохранить отчёт")
            QMessageBox.critical(None, "Ошибка сохранения", f"Не удалось сохранить отчёт:\n{e}")
            return

        QMessageBox.information(None, "Готово", f"Отчёт сохранён:\n{filename}")

