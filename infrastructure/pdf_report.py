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
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
)

from config import AppData, RGB_COLOR
from domain.hrv import EcgAnalysisResult
from domain.models import Patient, RecordInfo
from domain.respiratory import RespAnalysisResult
from domain.sleep_stage import SleepAnalysisResult
from utils.sleep_metrics import (
    get_stage_metrics, format_clock_time, format_minutes, to_hhmmss,
)

logger = logging.getLogger(__name__)

STAGE_Y = {
    "WAKE": 4, "REM": 3, "N1": 2, "N2": 1, "N3": 0,
}

# Приглушённая палитра, читаемая на экране и при печати.
STAGE_COLOR = {
    "WAKE": "#B0BEC5",
    "REM": "#F2A38A",
    "N1": "#A9DDD9",
    "N2": "#63C9C2",
    "N3": "#2E9E97",
}

matplotlib.use("Agg")

CONCLUSION_FILENAME = "conclusion.txt"
PDF_REPORT_FILENAME = "report.pdf"

# --- визуальная тема (акцент как в панели информации о записи) ---
ACCENT = colors.Color(RGB_COLOR[0] / 255, RGB_COLOR[1] / 255, RGB_COLOR[2] / 255)
ACCENT_DARK = colors.HexColor("#2A8F89")
ACCENT_LIGHT = colors.HexColor("#EAF8F7")
LINE = colors.HexColor("#D7EDEA")
LINE_SOFT = colors.HexColor("#E6EFEE")
TEXT = colors.HexColor("#1F2D2C")
TEXT_MUTED = colors.HexColor("#5F6F6E")
WHITE = colors.white

PAGE_W = 170 * mm  # контентная ширина при полях 20 мм


class PdfExporter:

    def __init__(self, app_data: AppData):
        self._sleep_analyse = None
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
        self._register_fonts()

        self.style_brand = ParagraphStyle(
            "Brand", fontName=self.font_bold, fontSize=18, leading=22, textColor=ACCENT_DARK,
            alignment=TA_LEFT, spaceAfter=1,
        )
        self.style_brand_sub = ParagraphStyle(
            "BrandSub", fontName=self.font_regular, fontSize=8, leading=10, textColor=TEXT_MUTED,
            spaceBefore=2,
        )
        self.style_small = ParagraphStyle(
            "Small", fontName=self.font_regular, fontSize=8, leading=10, textColor=TEXT_MUTED,
        )
        self.style_meta = ParagraphStyle(
            "Meta", fontName=self.font_regular, fontSize=8, leading=10, textColor=TEXT_MUTED,
            alignment=TA_LEFT,
        )
        self.style_section = ParagraphStyle(
            "Section", fontName=self.font_bold, fontSize=12, leading=15, textColor=TEXT,
            alignment=TA_LEFT, spaceBefore=0, spaceAfter=2,
        )
        self.style_field_label = ParagraphStyle(
            "FieldLabel", fontName=self.font_bold, fontSize=9, leading=12, textColor=TEXT,
        )
        self.style_field_value = ParagraphStyle(
            "FieldValue", fontName=self.font_regular, fontSize=9, leading=12, textColor=TEXT,
        )
        self.style_table_header = ParagraphStyle(
            "TableHeader", fontName=self.font_bold, fontSize=9, leading=12, textColor=TEXT,
        )
        self.style_conclusion = ParagraphStyle(
            "ConclusionText", fontName=self.font_regular, fontSize=10, leading=14, textColor=TEXT,
            alignment=TA_LEFT, spaceAfter=3,
        )

    def _register_fonts(self) -> None:
        """Регистрирует шрифт с поддержкой кириллицы для всего отчёта."""
        candidates = [
            (Path(r"C:\Windows\Fonts\arial.ttf"), Path(r"C:\Windows\Fonts\arialbd.ttf"), "PdfArial", "PdfArial-Bold"),
            (Path(r"C:\Windows\Fonts\calibri.ttf"), Path(r"C:\Windows\Fonts\calibrib.ttf"), "PdfCalibri", "PdfCalibri-Bold"),
            (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), "PdfDejaVu", "PdfDejaVu-Bold"),
            (Path("/usr/share/fonts/dejavu/DejaVuSans.ttf"), Path("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"), "PdfDejaVu", "PdfDejaVu-Bold"),
        ]
        for regular_path, bold_path, regular_name, bold_name in candidates:
            if not regular_path.exists():
                continue
            try:
                if regular_name not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(regular_name, str(regular_path)))
                if bold_path.exists() and bold_name not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(bold_name, str(bold_path)))
                self.font_regular = regular_name
                self.font_bold = bold_name if bold_path.exists() else regular_name
                logger.debug("Шрифт отчёта зарегистрирован: %s", regular_path)
                return
            except Exception as err:
                logger.warning("Не удалось зарегистрировать шрифт %s: %s", regular_path, err)

        logger.warning("Unicode-шрифт не найден, используется Helvetica")

    def _fmt_value(self, value, default: str = "—") -> str:
        if value is None:
            return default
        text = str(value).strip()
        return text if text else default

    def _fmt_birthday(self, value) -> str:
        if value is None:
            return "—"
        if isinstance(value, datetime):
            return value.strftime("%d.%m.%Y")
        if hasattr(value, "strftime"):
            try:
                return value.strftime("%d.%m.%Y")
            except Exception:
                pass
        text = str(value).strip()
        return text if text and text.lower() != "none" else "—"

    def _header(self) -> list:
        """Верхняя часть: бренд слева, метаданные справа, эмблема."""
        company_block = [
            Paragraph("Medical Computer System", self.style_brand),
            Paragraph("SomEEG / Sleep report", self.style_brand_sub),
            Spacer(1, 2 * mm),
            Paragraph("website: mks@mks.ru", self.style_small),
        ]

        meta_lines = []
        generated = datetime.now().strftime("%d.%m.%Y %H:%M")
        meta_lines.append(f"Generated: {generated}")
        if self._record_name:
            meta_lines.append(f"Record: {self._record_name}")
        if self._record_info and self._record_info.start_time:
            start = self._record_info.start_time
            try:
                meta_lines.append(f"Start: {start.strftime('%d.%m.%Y %H:%M:%S')}")
            except Exception:
                pass

        meta_block = [Paragraph(html.escape(line), self.style_meta) for line in meta_lines]

        if self._logo_path.exists():
            logo = Image(str(self._logo_path), width=22 * mm, height=22 * mm)
            logo.hAlign = "RIGHT"
            right_block = [logo, Spacer(1, 2 * mm)] + meta_block
        else:
            right_block = meta_block or [Spacer(1, 1)]

        header_table = Table([[company_block, right_block]], colWidths=[120 * mm, 50 * mm])
        header_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))

        accent_line = Table([[""]], colWidths=[PAGE_W], rowHeights=[1.2 * mm])
        accent_line.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), ACCENT),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))

        return [
            header_table,
            Spacer(1, 3 * mm),
            accent_line,
            Spacer(1, 5 * mm),
        ]

    def _section(self, title: str, subtitle: str | None = None) -> list:
        block = [Paragraph(html.escape(title), self.style_section)]
        if subtitle:
            block.append(Paragraph(html.escape(subtitle), self.style_small))
        block.append(Spacer(1, 2 * mm))
        return block

    def _patient_box(self) -> Table:
        """Карточка пациента."""
        patient = self._patient

        name = self._fmt_value(getattr(patient, "name", None), "Unknown / Не указано")
        sex = self._fmt_value(getattr(patient, "gender", None), "Unknown / Не указано")
        birthday = self._fmt_birthday(getattr(patient, "birthday", None))

        rows = [
            [Paragraph("Patient / Пациент", self.style_field_label), Paragraph(html.escape(name), self.style_field_value)],
            [Paragraph("Birthday / Дата рождения", self.style_field_label), Paragraph(html.escape(birthday), self.style_field_value)],
            [Paragraph("Sex / Пол", self.style_field_label), Paragraph(html.escape(sex), self.style_field_value)],
        ]

        table = Table(rows, colWidths=[58 * mm, 112 * mm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ACCENT_LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.8, LINE),
            ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE),
            ("LINEAFTER", (0, 0), (0, -1), 0.5, LINE),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F7FBFA")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return table

    def _build_metric_table(self, rows: list[tuple[str, str]]) -> Table:
        """Строит таблицу метрик (2 колонки) с единым стилем."""
        if not rows:
            rows = [("—", "—")]
        data = [[Paragraph(html.escape(str(a)), self.style_field_label),
                 Paragraph(html.escape(str(b)), self.style_field_value)] for a, b in rows]

        table = Table(data, colWidths=[56 * mm, 29 * mm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.8, LINE),
            ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE_SOFT),
            ("LINEAFTER", (0, 0), (0, -1), 0.5, LINE),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F7FBFA")),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, colors.HexColor("#FCFEFE")]),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F7FBFA")),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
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
            ("Longest Asystole [s]", f"{analysis.max_asystole_sec.value}", clock(analysis.max_asystole_sec.time)),
            ("Max HR [bpm]", f"{analysis.max_hr.value}", clock(analysis.max_hr.time)),
            ("Min HR [bpm]", f"{analysis.min_hr.value}", clock(analysis.min_hr.time)),
            ("Average HR [bpm]", f"{analysis.avg_hr}", "–"),
            ("Std. deviation [bpm]", f"{analysis.std_deviation_hr}", "–"),
        ]
        data = []
        for i, (a, b, c) in enumerate(rows):
            style = self.style_table_header if i == 0 else self.style_field_label
            value_style = self.style_table_header if i == 0 else self.style_field_value
            data.append([
                Paragraph(html.escape(str(a)), style),
                Paragraph(html.escape(str(b)), value_style),
                Paragraph(html.escape(str(c)), value_style),
            ])

        table = Table(data, colWidths=[44 * mm, 22 * mm, 24 * mm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.8, LINE),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE_SOFT),
            ("BACKGROUND", (0, 0), (-1, 0), ACCENT_LIGHT),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, colors.HexColor("#FCFEFE")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
            ("ALIGN", (1, 0), (-1, 0), "RIGHT"),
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
        """Добавляет заключение в отчёт при наличии conclusion.txt."""
        text = self._load_conclusion_text()
        if text is None:
            return []

        story: list = [Spacer(1, 4 * mm)]
        story.extend(self._section("Conclusion / Заключение"))
        for line in text.splitlines():
            if line.strip():
                story.append(Paragraph(html.escape(line).replace("  ", "&nbsp;&nbsp;"), self.style_conclusion))
            else:
                story.append(Spacer(1, 3 * mm))
        return story

    def _empty_plot(self, message: str) -> Image:
        fig, ax = plt.subplots(figsize=(9, 2.0), dpi=150)
        ax.text(0.5, 0.5, message, ha="center", va="center",
                transform=ax.transAxes, fontsize=10, color="#6B7C7B")
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor("#D7EDEA")
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        buf.seek(0)
        return Image(buf, width=PAGE_W, height=45 * mm)

    def _build_sleep_structure_pie(self, stages: dict) -> Image:
        """Круговая диаграмма распределения сна (WAKE/NREM/REM), % от всех стадий."""
        def total_sec_for(group: tuple[str, ...]) -> float:
            return sum(
                sum(end - start for start, end in stages.get(stage, []))
                for stage in group
            )

        nrem_sec = total_sec_for(("N1", "N2", "N3"))
        rem_sec = total_sec_for(("REM",))
        wake_sec = total_sec_for(("WAKE",))
        total_sec = wake_sec + nrem_sec + rem_sec

        if total_sec <= 0:
            return self._empty_plot("No sleep data")

        labels = []
        values = []
        colors = []
        if wake_sec > 0:
            labels.append("WAKE")
            values.append(wake_sec)
            colors.append(STAGE_COLOR["WAKE"])
        if nrem_sec > 0:
            labels.append("NREM (N1+N2+N3)")
            values.append(nrem_sec)
            colors.append(STAGE_COLOR["N2"])
        if rem_sec > 0:
            labels.append("REM")
            values.append(rem_sec)
            colors.append(STAGE_COLOR["REM"])

        fig, ax = plt.subplots(figsize=(4.8, 3.0), dpi=150)
        wedges, texts, autotexts = ax.pie(
            values,
            labels=None,
            colors=colors,
            autopct=lambda pct: f"{pct:.1f}%",
            startangle=90,
            pctdistance=0.72,
            wedgeprops={"linewidth": 0.8, "edgecolor": "white"},
        )
        for autotext in autotexts:
            autotext.set_fontsize(8)
            autotext.set_color("#1F2D2C")
        ax.axis("equal")
        ax.legend(
            wedges,
            [f"{label}: {value / total_sec * 100:.1f}%" for label, value in zip(labels, values)],
            loc="center left",
            bbox_to_anchor=(1.0, 0.5),
            frameon=False,
            fontsize=8,
        )
        ax.set_title("Sleep Stage Distribution, %", fontsize=9, color="#2F3D3C", pad=6)
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        buf.seek(0)
        return Image(buf, width=100 * mm, height=62 * mm)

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

        fig, ax = plt.subplots(figsize=(9.2, 2.5), dpi=150)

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
                edgecolor="white",
                linewidth=0.2,
            )

        ax.set_yticks([0, 1, 2, 3, 4])
        ax.set_yticklabels(["N3", "N2", "N1", "REM", "Wake"], fontsize=8, color="#2F3D3C")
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

        ax.tick_params(axis="x", labelsize=8, colors="#2F3D3C")
        ax.grid(axis="x", linestyle="--", color="#D7EDEA", alpha=0.9, linewidth=0.6)
        ax.grid(axis="y", linestyle=":", color="#E6EFEE", alpha=0.8, linewidth=0.6)

        for name, spine in ax.spines.items():
            if name in ("top", "right"):
                spine.set_visible(False)
            else:
                spine.set_color("#C9D8D7")
                spine.set_linewidth(0.6)

        # Компактная легенда стадий
        handles = [
            plt.Rectangle((0, 0), 1, 1, color=STAGE_COLOR[s], ec="white", lw=0.2)
            for s in ["WAKE", "REM", "N1", "N2", "N3"] if s in STAGE_COLOR
        ]
        labels = [s for s in ["WAKE", "REM", "N1", "N2", "N3"] if s in STAGE_COLOR]
        ax.legend(handles, labels, loc="upper right", ncol=5, fontsize=7,
                  frameon=False, bbox_to_anchor=(1.0, 1.18), handlelength=1.2, columnspacing=1.0)

        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        buf.seek(0)

        return Image(buf, width=PAGE_W, height=48 * mm)

    def _build_hr_histogram(self, height: float | None = None) -> Image:
        """Гистограмма распределения ЧСС."""
        if self._ecg_analyse is None or self._ecg_analyse.heart_rate is None:
            return self._empty_plot("No heart rate data")

        values = np.asarray(self._ecg_analyse.heart_rate, dtype=float)
        values = values[np.isfinite(values)]
        if values.size == 0:
            return self._empty_plot("No heart rate data")

        target_width = 77 * mm
        target_height = height if height is not None else 28 * mm
        fig, ax = plt.subplots(figsize=(6.2, 2.6), dpi=150)
        counts, bin_edges = np.histogram(values, bins=20)
        percentages = counts / counts.sum() * 100.0
        centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        ax.bar(
            centers,
            percentages,
            width=np.diff(bin_edges) * 0.82,
            color="#34B3AB",
            edgecolor="#8BCFCC",
            linewidth=0.4,
        )
        ax.set_xlabel("Heart rate [bpm]", fontsize=8, color="#2F3D3C")
        ax.set_ylabel("Sleep Time [%]", fontsize=8, color="#2F3D3C")
        ax.tick_params(axis="both", labelsize=7, colors="#2F3D3C")
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        ax.set_axisbelow(True)
        ax.grid(axis="y", linestyle="-", color="#DCEBEA", linewidth=0.6, alpha=0.9)
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color("#C9D8D7")
            spine.set_linewidth(0.6)
        ax.set_ylim(bottom=0.0)

        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        buf.seek(0)

        return Image(buf, width=target_width, height=target_height)

    def _build_resp_histogram(self, height: float | None = None) -> Image:
        """Гистограмма распределения частоты дыхания."""
        if self._resp_analyse is None or self._resp_analyse.resp_rate is None:
            return self._empty_plot("No respiratory rate data")

        values = np.asarray(self._resp_analyse.resp_rate, dtype=float)
        values = values[np.isfinite(values)]
        if values.size == 0:
            return self._empty_plot("No respiratory rate data")

        target_width = 77 * mm
        target_height = height if height is not None else 28 * mm
        fig, ax = plt.subplots(figsize=(6.2, 2.6), dpi=150)
        counts, bin_edges = np.histogram(values, bins=20)
        percentages = counts / counts.sum() * 100.0
        centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        ax.bar(
            centers,
            percentages,
            width=np.diff(bin_edges) * 0.82,
            color="#34B3AB",
            edgecolor="#8BCFCC",
            linewidth=0.4,
        )
        ax.set_xlabel("Respiratory rate [rpm]", fontsize=8, color="#2F3D3C")
        ax.set_ylabel("Sleep Time [%]", fontsize=8, color="#2F3D3C")
        ax.tick_params(axis="both", labelsize=7, colors="#2F3D3C")
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        ax.set_axisbelow(True)
        ax.grid(axis="y", linestyle="-", color="#DCEBEA", linewidth=0.6, alpha=0.9)
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color("#C9D8D7")
            spine.set_linewidth(0.6)
        ax.set_ylim(bottom=0.0)

        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", facecolor="white")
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
            ("Max Respiratory Rate [rpm]", f"{analysis.max_resp_rate.value}", clock(analysis.max_resp_rate.time)),
            ("Min Respiratory Rate [rpm]", f"{analysis.min_resp_rate.value}", clock(analysis.min_resp_rate.time)),
            ("Average Respiratory Rate [rpm]", f"{analysis.avg_resp_rate}", "–"),
        ]
        data = []
        for i, (a, b, c) in enumerate(rows):
            style = self.style_table_header if i == 0 else self.style_field_label
            value_style = self.style_table_header if i == 0 else self.style_field_value
            data.append([
                Paragraph(html.escape(str(a)), style),
                Paragraph(html.escape(str(b)), value_style),
                Paragraph(html.escape(str(c)), value_style),
            ])

        table = Table(data, colWidths=[44 * mm, 22 * mm, 24 * mm])
        table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.8, LINE),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE_SOFT),
            ("BACKGROUND", (0, 0), (-1, 0), ACCENT_LIGHT),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, colors.HexColor("#FCFEFE")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
            ("ALIGN", (1, 0), (-1, 0), "RIGHT"),
        ]))
        return table

    def _block_respiratory_analyse(self) -> list:
        resp_block = [Spacer(0, 4 * mm)]
        subtitle = f"Channel: {self._resp_analyse.channel_label}" if self._resp_analyse else None
        resp_block.extend(self._section("Respiratory Analysis / Дыхание", subtitle))

        if self._resp_analyse is None:
            resp_block.append(self._empty_plot("No respiratory data"))
            return resp_block

        left_table = self._build_resp_metric_table()
        _, table_height = left_table.wrap(90 * mm, 1000 * mm)
        resp_histogram = self._build_resp_histogram(height=max(table_height, 28 * mm))

        wrapper = Table(
            [[left_table, "", resp_histogram]],
            colWidths=[90 * mm, 3 * mm, 77 * mm],
        )
        wrapper.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))

        resp_block.append(wrapper)
        return resp_block

    def _block_hr_analyse(self) -> list:
        """блок анализа вариабельности ритма"""
        hr_block = [Spacer(0, 4 * mm)]
        subtitle = f"Channel: {self._ecg_analyse.channel_label}" if self._ecg_analyse else None
        hr_block.extend(self._section("Heart Rate / ЧСС", subtitle))

        if self._ecg_analyse is None:
            hr_block.append(self._empty_plot("No ECG data"))
            return hr_block

        left_table = self._build_hr_metric_table()
        _, table_height = left_table.wrap(90 * mm, 1000 * mm)
        hr_histogram = self._build_hr_histogram(height=max(table_height, 28 * mm))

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
        stages: dict = dict((self._sleep_analyse.sleep_stage if self._sleep_analyse else {}) or {})
        sleep_analyse = self._sleep_analyse

        if "channels" in stages:
            stages.pop("channels", None)

        channel_labels = sleep_analyse.channel_labels if sleep_analyse and sleep_analyse.channel_labels else []
        subtitle = f"Channels: {', '.join(channel_labels)}" if channel_labels else None

        if not stages:
            return [
                Spacer(0, 4 * mm),
                *self._section("Sleep Stages / Стадии сна", subtitle),
                self._empty_plot("No sleep stage data"),
            ]

        if sleep_analyse is None:
            left_metrics = [("No sleep metrics", "—")]
        else:
            left_metrics = [
                ("Total Sleep Time (TST)", to_hhmmss(sleep_analyse.total_sleep_time_sec)),
                ("Sleep Efficiency, %", f"{sleep_analyse.sleep_efficiency:.1f}"),
                ("N1 latency, min", format_minutes(sleep_analyse.latency_sec_n1)),
                ("N2 latency, min", format_minutes(sleep_analyse.latency_sec_n2)),
                ("N3 latency, min", format_minutes(sleep_analyse.latency_sec_n3)),
                ("REM latency, min", format_minutes(sleep_analyse.latency_sec_rem)),
            ]

        right_metrics = get_stage_metrics(stages, exclude=["ART", "UNS"])
        left_table = self._build_metric_table(left_metrics)
        right_table = self._build_metric_table(right_metrics)
        start_dt = self._record_info.start_time if self._record_info else None
        sleep_stage_plot = self._build_sleep_stage_plot(stages, start_datetime=start_dt)

        wrapper = Table([[left_table, "", right_table]], colWidths=[85 * mm, 0 * mm, 85 * mm])
        wrapper.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (2, 0), (2, 0), "RIGHT"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        sleep_structure_pie = self._build_sleep_structure_pie(stages)
        stage_block = [Spacer(0, 4 * mm)]
        stage_block.extend(self._section("Sleep Stages / Стадии сна", subtitle))
        stage_block.append(sleep_stage_plot)
        stage_block.append(Spacer(1, 4 * mm))
        stage_block.append(wrapper)
        stage_block.append(Spacer(1, 4 * mm))
        stage_block.append(sleep_structure_pie)

        return stage_block

    def load(
            self,
            patient: Patient, record_info: RecordInfo,
            sleep_analyse: SleepAnalysisResult | None,
            ecg_analyse: EcgAnalysisResult | None,
            resp_analyse: RespAnalysisResult | None,
            record_name: str | None = None):
        self._patient = patient
        self._record_info = record_info
        self._sleep_analyse =sleep_analyse
        self._ecg_analyse = ecg_analyse
        self._resp_analyse = resp_analyse
        self._record_name = record_name

    def clear(self) -> None:
        """ сброс данных закрытой или удалённой записи """
        self._patient = None
        self._record_info = None
        self._sleep_analyse = None
        self._ecg_analyse = None
        self._resp_analyse = None
        self._sleep_stage = None
        self._record_name = None
        self.filename = None

    @property
    def report_path(self) -> Path | None:
        """ путь к кэшу отчёта текущей записи """
        if not self._record_name:
            return None
        return self._app_data.path_to_records / self._record_name / PDF_REPORT_FILENAME

    def _draw_footer(self, canvas, doc) -> None:
        canvas.saveState()
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.6)
        canvas.line(20 * mm, 12 * mm, A4[0] - 20 * mm, 12 * mm)

        canvas.setFont(self.font_regular, 7)
        canvas.setFillColor(TEXT_MUTED)
        left = f"SomEEG report"
        if self._record_name:
            left += f" | {self._record_name}"
        generated = datetime.now().strftime("%d.%m.%Y %H:%M")
        right = f"Generated: {generated}   Page {doc.page}"

        canvas.drawString(20 * mm, 8.5 * mm, left[:120])
        canvas.drawRightString(A4[0] - 20 * mm, 8.5 * mm, right)
        canvas.restoreState()

    def build(self, path: str | Path) -> Path:
        """ строит pdf-отчёт по указанному пути """
        if self._patient is None:
            raise RuntimeError("Данные пациента не загружены")

        path = Path(path)

        doc = SimpleDocTemplate(
            str(path),
            pagesize=A4,
            leftMargin=20 * mm, rightMargin=20 * mm,
            topMargin=16 * mm, bottomMargin=16 * mm,
            title="Medical Computer System Report",
        )

        story = []
        story.extend(self._header())
        story.append(self._patient_box())
        story.extend(self._block_sleep_stages())
        story.extend(self._block_hr_analyse())
        story.extend(self._block_respiratory_analyse())
        story.extend(self._block_conclusion())

        doc.build(story, onFirstPage=self._draw_footer, onLaterPages=self._draw_footer)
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

        name_source = getattr(self._patient, "name", None) or "patient"
        safe_name = re.sub(r'[\\/:*?"<>|]+', "_", str(name_source)).strip() or "patient"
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
