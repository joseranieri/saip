"""
Módulo de Exportação Executiva em PDF do SAIP.

Gera dois tipos de relatórios PDF com renderização garantida de gráficos
(Plotly/Kaleido com fallback automático para Matplotlib em alta resolução):
  1. Relatório Individual Segmentado por Simulado (generate_segmented_pdf_report)
  2. Relatório Geral Consolidado da Evolução Temporal (generate_temporal_general_pdf_report)
"""

from datetime import datetime
from io import BytesIO
from pathlib import Path
import tempfile

from fpdf import FPDF
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.io as pio

from src.skills_catalog import DTYPE_LABELS_PT, METRIC_LABELS_PT
from src.ui.components import (
    get_categorical_columns,
    get_numeric_columns,
    sanitize_dataframe_columns,
)

MACRO_EIXOS_GLOSSARY_DF = pd.DataFrame([
    {
        "Macro-Eixo Cognitivo": "1. Compreensao e Localizacao Textual",
        "Prefixos / Codigos SAEB": "5L1.1, 5L1.2, 9L1.2.I, 9L1.2.D, 9L1.3.G, 9L1.3.I",
        "Dominios Cognitivos e Generos Aglomerados": (
            "Localizacao de informacoes explicitas, identificacao da ideia central, tema global "
            "e situacao comunicativa em textos jornalisticos, normativos, legais e reivindicatorios "
            "(carta de reclamacao, noticia, reportagem e estatutos)."
        ),
    },
    {
        "Macro-Eixo Cognitivo": "2. Generos e Estrutura Composicional",
        "Prefixos / Codigos SAEB": "Demais codigos 5L* e 9L* (ex.: 9L1.5.*, 9L2.1.*, 9L2.10.A)",
        "Dominios Cognitivos e Generos Aglomerados": (
            "Analise da organizacao estrutural, suporte e recursos grafico-espaciais ou sonoros "
            "de diferentes generos: narrativo literario (enredo, foco narrativo, conflito, desfecho), "
            "poemas, divulgacao cientifica, texto dramatico e midiatico."
        ),
    },
    {
        "Macro-Eixo Cognitivo": "3. Inferencia, Semantica e Senso Critico",
        "Prefixos / Codigos SAEB": "5L2.6-5L2.8, 5L3.1, 9L2.3, 9L2.6, 9L2.7, 9L2.9, 9L1.1.C, 9L1.4",
        "Dominios Cognitivos e Generos Aglomerados": (
            "Deducao de informacoes implicitas, sentido de palavras/expressoes, distincao entre "
            "fato e opiniao, reconhecimento de ironia/humor, estrategias argumentativas e persuasivas, "
            "e comparacao de confiabilidade entre diferentes midias."
        ),
    },
    {
        "Macro-Eixo Cognitivo": "4. Analise Linguistica e Coesao",
        "Prefixos / Codigos SAEB": "Todos os codigos 5AL* e 9AL* (ex.: 5AL1.5, 9AL1.1.*, 9AL2.*)",
        "Dominios Cognitivos e Generos Aglomerados": (
            "Mecanismos de referenciacao lexical e pronominal, conectivos e conjuncoes de progressao "
            "textual, efeitos de sentido da pontuacao/modalizacao, figuras de linguagem (metafora/comparacao) "
            "e variacao linguistica."
        ),
    },
])


def _safe_text(value: object) -> str:
    """Normaliza texto para compatibilidade segura com fontes padrão Latin-1 do PDF."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "-"
    txt = str(value).strip()
    if txt.lower() in {"", "none", "nan", "nat", "null", "<na>"}:
        return "-"
    replacements = {
        "—": "-",
        "–": "-",
        "≥": ">=",
        "≤": "<=",
        "Δ": "Delta",
        "→": "->",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
        "…": "...",
    }
    for old, new in replacements.items():
        txt = txt.replace(old, new)
    return txt.encode("latin-1", errors="replace").decode("latin-1")


# ==============================================================================
# RENDERIZADORES DE GRÁFICOS (PLOTLY + FALLBACK NATIVO MATPLOTLIB)
# ==============================================================================

def _plotly_to_png(fig, width: int = 960, height: int = 440) -> bytes | None:
    """Tenta converter uma figura Plotly em PNG via Kaleido."""
    try:
        fig.update_layout(
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#172B4D", size=12),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.22,
                xanchor="center",
                x=0.5,
                title_text="",
            ),
            margin=dict(l=35, r=25, t=55, b=105),
        )
        return pio.to_image(fig, format="png", width=width, height=height, scale=2)
    except Exception:
        return None


def _mpl_fig_to_bytes(fig) -> bytes:
    """Converte figura Matplotlib em bytes PNG em alta resolução."""
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def _chart_line(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    color_col: str | None = None,
    y_range: tuple[float, float] | None = (0, 100),
    show_values: bool = False,
) -> bytes | None:
    """Gera gráfico de linha (Plotly com fallback garantido em Matplotlib)."""
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return None

    # 1. Tentativa via Plotly
    if color_col and color_col in df.columns:
        fig = px.line(
            df,
            x=x_col,
            y=y_col,
            color=color_col,
            markers=True,
            title=title,
            template="plotly_white",
            range_y=list(y_range) if y_range else None,
        )
        fig.update_traces(line=dict(width=2.5), connectgaps=False)
    else:
        fig = px.line(
            df,
            x=x_col,
            y=y_col,
            markers=True,
            text=y_col if show_values else None,
            title=title,
            template="plotly_white",
            color_discrete_sequence=["#2B6CB0"],
            range_y=list(y_range) if y_range else None,
        )
        if show_values:
            fig.update_traces(textposition="top center", line=dict(width=3))

    png = _plotly_to_png(fig, height=420)
    if png:
        return png

    # 2. Fallback garantido via Matplotlib
    fig_m, ax = plt.subplots(figsize=(9.5, 4.3))
    palette = ["#2B6CB0", "#2F855A", "#D69E2E", "#C53030", "#6B46C1", "#008B8B"]

    if color_col and color_col in df.columns:
        x_labels = list(dict.fromkeys(df[x_col].astype(str).tolist()))
        x_map = {lbl: i for i, lbl in enumerate(x_labels)}

        for idx, (grp_name, grp_df) in enumerate(df.groupby(color_col, sort=False)):
            xs = [x_map[str(v)] for v in grp_df[x_col]]
            ys = pd.to_numeric(grp_df[y_col], errors="coerce").tolist()
            ax.plot(
                xs,
                ys,
                marker="o",
                linewidth=2.3,
                color=palette[idx % len(palette)],
                label=str(grp_name),
            )
        ax.set_xticks(range(len(x_labels)))
        ax.set_xticklabels(x_labels, rotation=20 if len(x_labels) > 6 else 0, ha="right" if len(x_labels) > 6 else "center")
        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.18),
            ncol=2,
            frameon=False,
            fontsize=8.5,
        )
    else:
        xs = df[x_col].astype(str).tolist()
        ys = pd.to_numeric(df[y_col], errors="coerce").tolist()
        ax.plot(range(len(xs)), ys, marker="o", linewidth=2.8, color="#2B6CB0")
        ax.set_xticks(range(len(xs)))
        ax.set_xticklabels(xs, rotation=20 if len(xs) > 6 else 0)
        if show_values:
            for i, yv in enumerate(ys):
                if pd.notna(yv):
                    ax.annotate(
                        f"{yv:.1f}%",
                        (i, yv),
                        textcoords="offset points",
                        xytext=(0, 8),
                        ha="center",
                        fontsize=8.5,
                        fontweight="bold",
                        color="#123B66",
                    )

    if y_range:
        ax.set_ylim(y_range[0], y_range[1])
    ax.set_title(title, fontsize=11.5, fontweight="bold", color="#123B66", pad=12)
    ax.set_ylabel(y_col, fontsize=9.5, color="#172B4D")
    ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD7E5")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig_m.tight_layout()
    return _mpl_fig_to_bytes(fig_m)


def _chart_bar(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    orientation: str = "v",
    color_col: str | None = None,
    color_map: dict[str, str] | None = None,
    val_range: tuple[float, float] | None = None,
) -> bytes | None:
    """Gera gráfico de barras vertical ou horizontal (Plotly + fallback Matplotlib)."""
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return None

    # 1. Tentativa via Plotly
    fig = px.bar(
        df,
        x=x_col,
        y=y_col,
        color=color_col if (color_col and color_col in df.columns) else None,
        orientation=orientation,
        title=title,
        template="plotly_white",
        color_discrete_map=color_map or {},
        color_discrete_sequence=["#2B6CB0"],
        range_x=list(val_range) if (val_range and orientation == "h") else None,
        range_y=list(val_range) if (val_range and orientation == "v") else None,
    )
    h_px = max(400, min(680, len(df) * 32)) if orientation == "h" else 380
    png = _plotly_to_png(fig, height=h_px)
    if png:
        return png

    # 2. Fallback garantido via Matplotlib
    if orientation == "h":
        fig_h = max(4.2, min(8.5, len(df) * 0.42))
        fig_m, ax = plt.subplots(figsize=(9.5, fig_h))
        labels = df[y_col].astype(str).tolist()
        vals = pd.to_numeric(df[x_col], errors="coerce").fillna(0).tolist()
        if color_col and color_col in df.columns and color_map:
            bar_colors = [color_map.get(str(c), "#2B6CB0") for c in df[color_col]]
        else:
            bar_colors = ["#2B6CB0"] * len(df)

        bars = ax.barh(range(len(labels)), vals, color=bar_colors, height=0.65)
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels, fontsize=8.5)
        if val_range:
            ax.set_xlim(val_range[0], val_range[1])
        for bar, v in zip(bars, vals):
            ax.text(
                min(v + 1.2, (val_range[1] - 4) if val_range else v + 1.2),
                bar.get_y() + bar.get_height() / 2,
                f"{v:.1f}%",
                va="center",
                fontsize=8,
                color="#172B4D",
                fontweight="bold",
            )
        if color_col and color_map:
            handles = [
                plt.Rectangle((0, 0), 1, 1, color=clr, label=lbl)
                for lbl, clr in color_map.items()
                if lbl in set(df[color_col].astype(str))
            ]
            if handles:
                ax.legend(
                    handles=handles,
                    loc="upper center",
                    bbox_to_anchor=(0.5, -0.12),
                    ncol=3,
                    frameon=False,
                    fontsize=8,
                )
        ax.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD7E5")
    else:
        fig_m, ax = plt.subplots(figsize=(9.5, 4.0))
        labels = [str(v)[:24] for v in df[x_col].tolist()]
        vals = pd.to_numeric(df[y_col], errors="coerce").fillna(0).tolist()
        if color_col and color_col in df.columns and color_map:
            bar_colors = [color_map.get(str(c), "#2B6CB0") for c in df[color_col]]
        else:
            bar_colors = ["#2B6CB0"] * len(df)

        bars = ax.bar(range(len(labels)), vals, color=bar_colors, width=0.58)
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=28 if len(labels) > 5 else 0, ha="right" if len(labels) > 5 else "center", fontsize=8.5)
        if val_range:
            ax.set_ylim(val_range[0], val_range[1])
        for bar, v in zip(bars, vals):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + (max(vals) * 0.02 if max(vals) > 0 else 0.5),
                f"{v:.1f}" if isinstance(v, float) and not v.is_integer() else f"{int(v)}",
                ha="center",
                fontsize=8,
                color="#172B4D",
                fontweight="bold",
            )
        ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD7E5")

    ax.set_title(title, fontsize=11.5, fontweight="bold", color="#123B66", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig_m.tight_layout()
    return _mpl_fig_to_bytes(fig_m)


def _chart_hist_and_box(series: pd.Series, col_name: str) -> bytes | None:
    """Gera painel duplo: Histograma (esquerda) + Diagrama de Caixa / Boxplot (direita)."""
    clean_s = pd.to_numeric(series, errors="coerce").dropna()
    if clean_s.empty:
        return None

    # 1. Tentativa via Plotly
    fig = px.histogram(
        x=clean_s,
        marginal="box",
        title=f"Distribuicao e Diagrama de Caixa: {col_name}",
        labels={"x": col_name, "count": "Frequencia"},
        template="plotly_white",
        color_discrete_sequence=["#2B6CB0"],
    )
    png = _plotly_to_png(fig, height=370)
    if png:
        return png

    # 2. Fallback garantido via Matplotlib (Histograma + Boxplot lado a lado)
    fig_m, (ax_hist, ax_box) = plt.subplots(
        1, 2, figsize=(9.5, 3.6), gridspec_kw={"width_ratios": [2.2, 1]}
    )

    ax_hist.hist(clean_s, bins="auto", color="#2B6CB0", edgecolor="#FFFFFF", alpha=0.9)
    mean_v = float(clean_s.mean())
    ax_hist.axvline(mean_v, color="#C53030", linestyle="--", linewidth=1.6, label=f"Media: {mean_v:.2f}")
    ax_hist.set_title(f"Histograma: {col_name}", fontsize=10.5, fontweight="bold", color="#123B66")
    ax_hist.set_xlabel(col_name, fontsize=9)
    ax_hist.set_ylabel("Frequencia", fontsize=9)
    ax_hist.legend(frameon=False, fontsize=8.5)
    ax_hist.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD7E5")
    ax_hist.spines["top"].set_visible(False)
    ax_hist.spines["right"].set_visible(False)

    ax_box.boxplot(
        clean_s,
        vert=True,
        patch_artist=True,
        boxprops=dict(facecolor="#DCE6F1", edgecolor="#2B6CB0", linewidth=1.5),
        medianprops=dict(color="#C53030", linewidth=2),
        whiskerprops=dict(color="#2B6CB0"),
        capprops=dict(color="#2B6CB0"),
    )
    ax_box.set_title("Diagrama de Caixa", fontsize=10.5, fontweight="bold", color="#123B66")
    ax_box.set_xticks([1])
    ax_box.set_xticklabels([col_name[:18]], fontsize=8.5)
    ax_box.grid(axis="y", linestyle="--", alpha=0.4, color="#CBD7E5")
    ax_box.spines["top"].set_visible(False)
    ax_box.spines["right"].set_visible(False)

    fig_m.tight_layout()
    return _mpl_fig_to_bytes(fig_m)


# ==============================================================================
# TEMPLATE PDF INSTITUCIONAL
# ==============================================================================

class SAIPReportPDF(FPDF):
    """Template institucional do relatório pedagógico em PDF do SAIP."""

    def __init__(self, dataset_name: str, logo_path: Path | None = None):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.dataset_name = _safe_text(dataset_name)
        self.logo_path = logo_path
        self.set_auto_page_break(auto=True, margin=18)

    def header(self):
        # Barra superior em azul institucional mais claro (#2B6CB0)
        self.set_fill_color(43, 108, 176)
        self.rect(0, 0, 210, 20, style="F")

        has_logo = False
        if self.logo_path and self.logo_path.exists():
            try:
                self.image(str(self.logo_path), x=10, y=3.5, h=13)
                has_logo = True
            except Exception:
                has_logo = False

        # Deslocamento horizontal de +40 px (~11 mm) após a área da logo
        text_x = 34 if has_logo else 23

        self.set_xy(text_x, 4.5)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(255, 255, 255)
        self.cell(
            0,
            5.5,
            "SAIP | Sistema de Analise Estatistica e Inteligencia Pedagogica",
            ln=True,
        )
        self.set_x(text_x)
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(235, 244, 255)
        self.cell(0, 4.5, f"Base analisada: {self.dataset_name}", ln=True)
        self.ln(9)

    def footer(self):
        self.set_y(-13)
        self.set_draw_color(203, 215, 229)
        self.line(12, self.get_y(), 198, self.get_y())
        self.set_font("Helvetica", "", 8)
        self.set_text_color(82, 101, 125)
        gerado_em = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.cell(95, 8, f"Relatorio gerado em {gerado_em}", align="L")
        self.cell(91, 8, f"Pagina {self.page_no()}/{{nb}}", align="R")

    def add_section_banner(self, number: str, title: str, subtitle: str = "") -> None:
        if self.get_y() > 235:
            self.add_page()
        self.ln(3)
        self.set_fill_color(245, 248, 252)
        self.set_draw_color(43, 108, 176)
        y_start = self.get_y()
        box_h = 15 if subtitle else 10
        self.rect(12, y_start, 186, box_h, style="F")
        self.set_fill_color(43, 108, 176)
        self.rect(12, y_start, 2.5, box_h, style="F")

        self.set_xy(17, y_start + 2)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(18, 59, 102)
        self.cell(0, 5, _safe_text(f"{number}. {title}"), ln=True)

        if subtitle:
            self.set_x(17)
            self.set_font("Helvetica", "", 8.5)
            self.set_text_color(82, 101, 125)
            self.cell(0, 4.5, _safe_text(subtitle), ln=True)

        self.set_y(y_start + box_h + 4)

    def add_kpi_cards(self, kpis: list[tuple[str, str]]) -> None:
        if not kpis:
            return
        if self.get_y() > 250:
            self.add_page()

        cols = min(len(kpis), 4)
        gap = 4
        total_w = 186
        card_w = (total_w - gap * (cols - 1)) / cols
        card_h = 18
        y0 = self.get_y()

        for idx, (label, value) in enumerate(kpis[:4]):
            x0 = 12 + idx * (card_w + gap)
            self.set_fill_color(245, 248, 252)
            self.set_draw_color(220, 230, 241)
            self.rect(x0, y0, card_w, card_h, style="DF")

            self.set_xy(x0 + 3, y0 + 2.5)
            self.set_font("Helvetica", "", 7.5)
            self.set_text_color(82, 101, 125)
            self.cell(card_w - 6, 4, _safe_text(label), ln=True)

            self.set_x(x0 + 3)
            self.set_font("Helvetica", "B", 11)
            self.set_text_color(18, 59, 102)
            self.cell(card_w - 6, 7, _safe_text(value), ln=True)

        self.set_y(y0 + card_h + 5)

    def add_styled_table(
        self,
        df: pd.DataFrame,
        col_widths: list[float] | None = None,
        max_rows: int = 40,
    ) -> None:
        if df.empty:
            return

        clean_df = sanitize_dataframe_columns(df).head(max_rows).copy()
        num_cols = len(clean_df.columns)
        if col_widths is None:
            col_widths = [186.0 / num_cols] * num_cols

        if self.get_y() > 255:
            self.add_page()

        self.set_fill_color(43, 108, 176)
        self.set_text_color(255, 255, 255)
        self.set_draw_color(203, 215, 229)
        self.set_font("Helvetica", "B", 8)

        self.set_x(12)
        for col, w in zip(clean_df.columns, col_widths):
            max_chars = max(6, int(w / 2.0))
            header_txt = _safe_text(col)[:max_chars]
            self.cell(w, 7, header_txt, border=1, align="L", fill=True)
        self.ln()

        self.set_font("Helvetica", "", 7.5)
        for row_idx, (_, row) in enumerate(clean_df.iterrows()):
            if self.get_y() > 268:
                self.add_page()
                self.set_fill_color(43, 108, 176)
                self.set_text_color(255, 255, 255)
                self.set_font("Helvetica", "B", 8)
                self.set_x(12)
                for col, w in zip(clean_df.columns, col_widths):
                    max_chars = max(6, int(w / 2.0))
                    self.cell(w, 7, _safe_text(col)[:max_chars], border=1, align="L", fill=True)
                self.ln()
                self.set_font("Helvetica", "", 7.5)

            if row_idx % 2 == 1:
                self.set_fill_color(248, 250, 253)
            else:
                self.set_fill_color(255, 255, 255)

            self.set_text_color(23, 43, 77)
            self.set_x(12)
            for col, w in zip(clean_df.columns, col_widths):
                val = row[col]
                if isinstance(val, float) and pd.notna(val):
                    txt = f"{val:.2f}"
                else:
                    txt = _safe_text(val)
                max_chars = max(6, int(w / 1.9))
                if len(txt) > max_chars:
                    txt = txt[: max_chars - 3] + "..."
                self.cell(w, 6.2, txt, border=1, align="L", fill=True)
            self.ln()

        self.ln(4)

    def add_chart_image(self, png_bytes: bytes | None, img_width: float = 182) -> None:
        if not png_bytes:
            return
        if self.get_y() > 175:
            self.add_page()

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            tmp.write(png_bytes)
            tmp_path = Path(tmp.name)

        try:
            x_pos = 12 + (186 - img_width) / 2
            self.image(str(tmp_path), x=x_pos, w=img_width)
            self.ln(4)
        finally:
            tmp_path.unlink(missing_ok=True)

    def add_macro_eixos_glossary(self, section_number: str) -> None:
        """Renderiza ao final do PDF a tabela metodológica dos 4 Macro-Eixos Cognitivos."""
        self.add_page()
        self.add_section_banner(
            section_number,
            "Nota Metodologica: Aglomeracao dos Macro-Eixos Cognitivos",
            "Correspondencia entre os dominios cognitivos, generos textuais e codigos SAEB (5o e 9o Ano).",
        )

        col_widths = [46.0, 44.0, 96.0]
        headers = list(MACRO_EIXOS_GLOSSARY_DF.columns)

        self.set_fill_color(43, 108, 176)
        self.set_text_color(255, 255, 255)
        self.set_draw_color(203, 215, 229)
        self.set_font("Helvetica", "B", 8)

        self.set_x(12)
        for header_txt, w in zip(headers, col_widths):
            self.cell(w, 7, _safe_text(header_txt), border=1, align="L", fill=True)
        self.ln()

        line_h = 4.6
        for row_idx, (_, row) in enumerate(MACRO_EIXOS_GLOSSARY_DF.iterrows()):
            texts = [_safe_text(row[col]) for col in headers]

            max_lines = 1
            for col_i, (txt, w) in enumerate(zip(texts, col_widths)):
                self.set_font("Helvetica", "B" if col_i == 0 else "", 7.5)
                lines = self.multi_cell(w, line_h, txt, dry_run=True, output="LINES")
                max_lines = max(max_lines, len(lines))

            row_h = max_lines * line_h + 3.0
            y_start = self.get_y()

            if row_idx % 2 == 1:
                self.set_fill_color(248, 250, 253)
            else:
                self.set_fill_color(255, 255, 255)

            x_cursor = 12.0
            for col_i, (txt, w) in enumerate(zip(texts, col_widths)):
                self.rect(x_cursor, y_start, w, row_h, style="DF")
                self.set_xy(x_cursor + 1.5, y_start + 1.5)
                if col_i == 0:
                    self.set_font("Helvetica", "B", 7.5)
                    self.set_text_color(18, 59, 102)
                else:
                    self.set_font("Helvetica", "", 7.5)
                    self.set_text_color(23, 43, 77)
                self.multi_cell(w - 3.0, line_h, txt, border=0, align="L")
                x_cursor += w

            self.set_y(y_start + row_h)

        self.ln(4)


# ==============================================================================
# GERADOR 1: RELATÓRIO GERAL CONSOLIDADO (EVOLUÇÃO TEMPORAL)
# ==============================================================================

def generate_temporal_general_pdf_report(
    selected_year: int,
    timeline_df: pd.DataFrame,
    macro_df: pd.DataFrame | None = None,
    skills_temp_df: pd.DataFrame | None = None,
    per_simulado_summaries: list[dict] | None = None,
    logo_path: Path | None = None,
) -> bytes:
    """
    Gera o Relatório Geral Consolidado do Ciclo Anual (1º ao 8º Simulado):
      1. Síntese Longitudinal do Ano Letivo (KPIs, Curva Geral e Tabela de Evolução)
      2. Evolução Contínua por Macro-Eixo Cognitivo
      3. Pareamento Longitudinal de Habilidades SAEB (Gráfico + Matriz)
      4. Detalhamento Individual por Simulado Importado (Gráfico + Tabela)
      5. Nota Metodológica dos Macro-Eixos Cognitivos
    """
    pdf = SAIPReportPDF(
        dataset_name=f"Relatorio Geral Consolidado - Ciclo Anual {selected_year}",
        logo_path=logo_path,
    )
    pdf.alias_nb_pages()
    pdf.add_page()

    # ==========================================================================
    # SEÇÃO 1: SÍNTESE LONGITUDINAL DO CICLO ANUAL
    # ==========================================================================
    pdf.add_section_banner(
        "1",
        f"Sintese Longitudinal dos Simulados ({selected_year})",
        "Consolidacao geral de todas as edicoes aplicadas e importadas no ciclo anual.",
    )

    first_sim = timeline_df.iloc[0]
    last_sim = timeline_df.iloc[-1]
    net_gain = round(
        float(last_sim["Aproveitamento Médio (%)"])
        - float(first_sim["Aproveitamento Médio (%)"]),
        2,
    )

    pdf.add_kpi_cards([
        ("Simulados na Serie", f"{len(timeline_df)} de 8"),
        (f"Base ({first_sim['Simulado']})", f"{first_sim['Aproveitamento Médio (%)']:.1f}%"),
        (f"Ultimo ({last_sim['Simulado']})", f"{last_sim['Aproveitamento Médio (%)']:.1f}%"),
        ("Variacao Acumulada", f"{net_gain:+.1f} p.p."),
    ])

    pdf.add_chart_image(
        _chart_line(
            timeline_df,
            x_col="Simulado",
            y_col="Aproveitamento Médio (%)",
            title=f"Evolucao do Aproveitamento Medio Geral - {selected_year}",
            y_range=(0, 100),
            show_values=True,
        )
    )

    cols_tl = [
        c
        for c in [
            "Simulado",
            "Registros",
            "Aproveitamento Médio (%)",
            "Variação (Δ p.p.)",
            "Dispersão entre Habilidades (DP)",
        ]
        if c in timeline_df.columns
    ]
    pdf.add_styled_table(timeline_df[cols_tl], col_widths=[36, 30, 42, 36, 42])

    # ==========================================================================
    # SEÇÃO 2: EVOLUÇÃO POR MACRO-EIXO COGNITIVO
    # ==========================================================================
    if macro_df is not None and not macro_df.empty:
        pdf.add_page()
        pdf.add_section_banner(
            "2",
            "Evolucao Continua por Macro-Eixo Cognitivo",
            "Comparabilidade longitudinal nos 4 dominios cognitivos da matriz SAEB/BNCC.",
        )

        simulados_ord = [f"{n}º Simulado" for n in sorted(macro_df["Ordem"].unique())]
        eixos_ord = sorted(macro_df["Macro-Eixo"].unique())
        grade = pd.MultiIndex.from_product(
            [simulados_ord, eixos_ord],
            names=["Simulado", "Macro-Eixo"],
        ).to_frame(index=False)

        macro_plot = grade.merge(
            macro_df[["Simulado", "Macro-Eixo", "Aproveitamento (%)"]],
            on=["Simulado", "Macro-Eixo"],
            how="left",
        )

        pdf.add_chart_image(
            _chart_line(
                macro_plot,
                x_col="Simulado",
                y_col="Aproveitamento (%)",
                color_col="Macro-Eixo",
                title="Desempenho por Macro-Eixo ao Longo dos Simulados",
                y_range=(0, 100),
            )
        )

        pivot_macro = (
            macro_df.pivot_table(
                index="Macro-Eixo",
                columns="Simulado",
                values="Aproveitamento (%)",
                aggfunc="mean",
            )
            .reset_index()
        )
        ordered_cols = ["Macro-Eixo"] + [s for s in simulados_ord if s in pivot_macro.columns]
        pdf.add_styled_table(pivot_macro[ordered_cols])

    # ==========================================================================
    # SEÇÃO 3: PAREAMENTO DE HABILIDADES SAEB AO LONGO DO CICLO
    # ==========================================================================
    if skills_temp_df is not None and not skills_temp_df.empty:
        pdf.add_page()
        pdf.add_section_banner(
            "3",
            "Pareamento Longitudinal de Habilidades SAEB",
            "Curva de aprendizagem e evolucao do aproveitamento por descritor.",
        )

        counts = skills_temp_df.groupby("Código SAEB")["Simulado"].nunique()
        recorrentes = sorted(counts[counts >= 2].index.tolist())
        target_codes = recorrentes[:6] if recorrentes else sorted(counts.index.tolist())[:6]

        if target_codes:
            chart_skills_df = skills_temp_df[
                skills_temp_df["Código SAEB"].isin(target_codes)
            ]
            pdf.add_chart_image(
                _chart_line(
                    chart_skills_df,
                    x_col="Simulado",
                    y_col="Aproveitamento (%)",
                    color_col="Código SAEB",
                    title="Curva de Aprendizagem por Codigo SAEB (Habilidades Recorrentes)",
                    y_range=(0, 100),
                )
            )

        simulados_ord = [f"{n}º Simulado" for n in sorted(skills_temp_df["Ordem"].unique())]
        pivot_saeb = (
            skills_temp_df.pivot_table(
                index=["Código SAEB", "Descrição"],
                columns="Simulado",
                values="Aproveitamento (%)",
                aggfunc="mean",
            )
            .reset_index()
        )
        sim_cols = [s for s in simulados_ord if s in pivot_saeb.columns]
        pivot_saeb = pivot_saeb[["Código SAEB", "Descrição"] + sim_cols]

        n_sims = len(sim_cols)
        rem_w = max(84.0, 186.0 - 20.0 - 66.0)
        sim_w = rem_w / max(1, n_sims)
        widths = [20.0, 66.0] + [sim_w] * n_sims
        pdf.add_styled_table(pivot_saeb, col_widths=widths, max_rows=60)

    # ==========================================================================
    # SEÇÃO 4: SÍNTESE INDIVIDUAL POR SIMULADO IMPORTADO
    # ==========================================================================
    color_map = {
        "Adequado (≥ 70%)": "#2F855A",
        "Intermediário (50% - 69%)": "#D69E2E",
        "Crítico / Recomposição (< 50%)": "#C53030",
        "Sem dados": "#718096",
    }

    if per_simulado_summaries:
        for sim_info in per_simulado_summaries:
            sim_label = sim_info["simulado_label"]
            sim_name = sim_info["name"]
            sum_df = sim_info["summary_df"]
            if sum_df.empty:
                continue

            pdf.add_page()
            pdf.add_section_banner(
                "4",
                f"Detalhamento por Edicao: {sim_label}",
                f"Identificacao: {sim_name} | Registros avaliados: {sim_info['row_count']}",
            )

            best_r = sum_df.loc[sum_df["Aproveitamento (%)"].idxmax()]
            worst_r = sum_df.loc[sum_df["Aproveitamento (%)"].idxmin()]
            pdf.add_kpi_cards([
                ("Indicadores", str(len(sum_df))),
                ("Media da Edicao", f"{sum_df['Aproveitamento (%)'].mean():.1f}%"),
                ("Maior Dominio", f"{best_r['Código SAEB']} ({best_r['Aproveitamento (%)']:.1f}%)"),
                ("Foco Recomposicao", f"{worst_r['Código SAEB']} ({worst_r['Aproveitamento (%)']:.1f}%)"),
            ])

            plot_ed = sum_df.sort_values("Aproveitamento (%)", ascending=True).copy()
            plot_ed["Rotulo"] = plot_ed.apply(
                lambda r: (
                    f"{r['Código SAEB']} ({r['Coluna no Arquivo']})"
                    if r["Código SAEB"] != "Não mapeado"
                    else str(r["Coluna no Arquivo"])
                ),
                axis=1,
            )
            pdf.add_chart_image(
                _chart_bar(
                    plot_ed,
                    x_col="Aproveitamento (%)",
                    y_col="Rotulo",
                    title=f"Desempenho por Habilidade - {sim_label}",
                    orientation="h",
                    color_col="Nível Pedagógico",
                    color_map=color_map,
                    val_range=(0, 100),
                )
            )

            skill_cols = [
                c
                for c in [
                    "Código SAEB",
                    "Código BNCC",
                    "Descrição da Habilidade",
                    "Aproveitamento (%)",
                    "Mediana",
                    "Nível Pedagógico",
                ]
                if c in sum_df.columns
            ]
            pdf.add_styled_table(
                sum_df[skill_cols],
                col_widths=[22, 22, 68, 24, 18, 32],
                max_rows=55,
            )

    pdf.add_macro_eixos_glossary("5")
    return bytes(pdf.output())


# ==============================================================================
# GERADOR 2: RELATÓRIO SEGMENTADO POR SIMULADO
# ==============================================================================

def generate_segmented_pdf_report(
    df: pd.DataFrame,
    metrics: dict,
    dataset_name: str,
    skill_summary_df: pd.DataFrame | None = None,
    temporal_timeline_df: pd.DataFrame | None = None,
    temporal_macro_df: pd.DataFrame | None = None,
    logo_path: Path | None = None,
) -> bytes:
    """
    Constrói o relatório PDF segmentado do simulado ativo na sessão,
    incluindo todos os gráficos de todas as abas analíticas.
    """
    clean_df = sanitize_dataframe_columns(df)
    pdf = SAIPReportPDF(dataset_name=dataset_name, logo_path=logo_path)
    pdf.alias_nb_pages()
    pdf.add_page()

    # ==========================================================================
    # SEÇÃO 1: VISÃO GERAL DA BASE ANALISADA
    # ==========================================================================
    overview = metrics.get("overview", {})
    total_rows = overview.get("rows", len(clean_df))
    total_cols = overview.get("columns", len(clean_df.columns))
    missing = overview.get("missing_values", int(clean_df.isna().sum().sum()))
    duplicated = overview.get("duplicate_rows", int(clean_df.duplicated().sum()))

    num_count = len(get_numeric_columns(clean_df))
    cat_count = len(get_categorical_columns(clean_df))

    pdf.add_section_banner(
        "1",
        "Visao Geral da Base Analisada",
        "Resumo estrutural, volumetria de registros, composicao de variaveis e integridade.",
    )
    pdf.add_kpi_cards([
        ("Registros Avaliados", f"{total_rows:,}"),
        ("Variaveis Ativas", str(total_cols)),
        ("Valores Ausentes", f"{missing:,}"),
        ("Duplicidades", f"{duplicated:,}"),
    ])

    comp_df = pd.DataFrame({
        "Tipo": ["Variaveis Numericas", "Variaveis Categoricas"],
        "Quantidade": [num_count, cat_count],
    })
    pdf.add_chart_image(
        _chart_bar(
            comp_df,
            x_col="Tipo",
            y_col="Quantidade",
            title="Composicao Estrutural das Variaveis da Base",
            orientation="v",
        )
    )

    # ==========================================================================
    # SEÇÃO 2: EVOLUÇÃO TEMPORAL DOS SIMULADOS (CICLO ANUAL)
    # ==========================================================================
    if temporal_timeline_df is not None and not temporal_timeline_df.empty:
        pdf.add_section_banner(
            "2",
            "Evolucao Temporal dos Simulados (Ciclo Anual)",
            "Progressao longitudinal do aproveitamento medio geral e por Macro-Eixo Cognitivo.",
        )

        first_sim = temporal_timeline_df.iloc[0]
        last_sim = temporal_timeline_df.iloc[-1]
        net_gain = round(
            float(last_sim["Aproveitamento Médio (%)"])
            - float(first_sim["Aproveitamento Médio (%)"]),
            2,
        )
        pdf.add_kpi_cards([
            ("Simulados na Serie", f"{len(temporal_timeline_df)} de 8"),
            ("Base (" + str(first_sim["Simulado"]) + ")", f"{first_sim['Aproveitamento Médio (%)']:.1f}%"),
            ("Ultimo (" + str(last_sim["Simulado"]) + ")", f"{last_sim['Aproveitamento Médio (%)']:.1f}%"),
            ("Variacao Acumulada", f"{net_gain:+.1f} p.p."),
        ])

        pdf.add_chart_image(
            _chart_line(
                temporal_timeline_df,
                x_col="Simulado",
                y_col="Aproveitamento Médio (%)",
                title="Evolucao do Aproveitamento Medio Geral (%)",
                y_range=(0, 100),
                show_values=True,
            )
        )

        cols_tl = [
            c
            for c in [
                "Simulado",
                "Registros",
                "Aproveitamento Médio (%)",
                "Variação (Δ p.p.)",
                "Dispersão entre Habilidades (DP)",
            ]
            if c in temporal_timeline_df.columns
        ]
        pdf.add_styled_table(temporal_timeline_df[cols_tl])

        if temporal_macro_df is not None and not temporal_macro_df.empty:
            pdf.add_chart_image(
                _chart_line(
                    temporal_macro_df,
                    x_col="Simulado",
                    y_col="Aproveitamento (%)",
                    color_col="Macro-Eixo",
                    title="Desempenho por Macro-Eixo Cognitivo ao Longo dos Simulados",
                    y_range=(0, 100),
                )
            )

    # ==========================================================================
    # SEÇÃO 3: ANÁLISE PEDAGÓGICA POR HABILIDADES (SAEB / BNCC)
    # ==========================================================================
    if skill_summary_df is not None and not skill_summary_df.empty:
        pdf.add_page()
        pdf.add_section_banner(
            "3",
            "Analise Pedagogica por Habilidades (SAEB / BNCC)",
            "Aproveitamento por descritor, distribuicao de proficiencia e desempenho por Macro-Eixo.",
        )

        mapped_count = int((skill_summary_df["Código SAEB"] != "Não mapeado").sum())
        worst_row = skill_summary_df.loc[skill_summary_df["Aproveitamento (%)"].idxmin()]

        pdf.add_kpi_cards([
            ("Indicadores Avaliados", str(len(skill_summary_df))),
            ("Habilidades SAEB", str(mapped_count)),
            ("Media Geral", f"{skill_summary_df['Aproveitamento (%)'].mean():.1f}%"),
            ("Menor Aproveitamento", f"{worst_row['Código SAEB']} ({worst_row['Aproveitamento (%)']:.1f}%)"),
        ])

        plot_skills = skill_summary_df.sort_values("Aproveitamento (%)", ascending=True).copy()
        plot_skills["Rotulo"] = plot_skills.apply(
            lambda r: (
                f"{r['Código SAEB']} ({r['Coluna no Arquivo']})"
                if r["Código SAEB"] != "Não mapeado"
                else str(r["Coluna no Arquivo"])
            ),
            axis=1,
        )
        color_map = {
            "Adequado (≥ 70%)": "#2F855A",
            "Intermediário (50% - 69%)": "#D69E2E",
            "Crítico / Recomposição (< 50%)": "#C53030",
            "Sem dados": "#718096",
        }

        # Gráfico 3A: Barras horizontais por habilidade
        pdf.add_chart_image(
            _chart_bar(
                plot_skills,
                x_col="Aproveitamento (%)",
                y_col="Rotulo",
                title="Desempenho por Habilidade / Indicador (%)",
                orientation="h",
                color_col="Nível Pedagógico",
                color_map=color_map,
                val_range=(0, 100),
            )
        )

        # Gráfico 3B: Quantidade de habilidades por Nível Pedagógico
        nivel_counts = (
            skill_summary_df["Nível Pedagógico"]
            .value_counts()
            .rename_axis("Nivel")
            .reset_index(name="Habilidades")
        )
        pdf.add_chart_image(
            _chart_bar(
                nivel_counts,
                x_col="Nivel",
                y_col="Habilidades",
                title="Distribuicao de Habilidades por Nivel Pedagogico",
                orientation="v",
                color_col="Nivel",
                color_map=color_map,
            )
        )

        # Gráfico 3C: Aproveitamento médio por Macro-Eixo nesta edição
        if "Macro-Eixo" in skill_summary_df.columns:
            eixo_avg = (
                skill_summary_df.groupby("Macro-Eixo", as_index=False)["Aproveitamento (%)"]
                .mean()
                .sort_values("Aproveitamento (%)", ascending=True)
            )
            pdf.add_chart_image(
                _chart_bar(
                    eixo_avg,
                    x_col="Aproveitamento (%)",
                    y_col="Macro-Eixo",
                    title="Aproveitamento Medio por Macro-Eixo Cognitivo (%)",
                    orientation="h",
                    val_range=(0, 100),
                )
            )

        skill_cols = [
            c
            for c in [
                "Código SAEB",
                "Código BNCC",
                "Descrição da Habilidade",
                "Aproveitamento (%)",
                "Mediana",
                "Nível Pedagógico",
            ]
            if c in skill_summary_df.columns
        ]
        pdf.add_styled_table(
            skill_summary_df[skill_cols],
            col_widths=[22, 22, 68, 24, 18, 32],
            max_rows=50,
        )

    # ==========================================================================
    # SEÇÃO 4: ESTATÍSTICAS DESCRITIVAS (HISTOGRAMAS + DIAGRAMAS DE CAIXA)
    # ==========================================================================
    numeric_metrics = metrics.get("numeric", {})
    if numeric_metrics:
        pdf.add_page()
        pdf.add_section_banner(
            "4",
            "Estatisticas Descritivas das Variaveis Numericas",
            "Medidas de tendencia central, dispersao, histogramas e diagramas de caixa.",
        )

        num_table = pd.DataFrame(numeric_metrics).T.rename(
            columns=lambda col: METRIC_LABELS_PT.get(str(col).strip().lower(), col)
        ).reset_index(names="Variável")
        pdf.add_styled_table(num_table, max_rows=40)

        # Gera Histograma + Boxplot para as principais variáveis numéricas (até 6)
        valid_num_cols = [
            c for c in numeric_metrics.keys()
            if c in clean_df.columns and c not in {"Ordem_Simulado", "Ano_Letivo"}
        ]
        for num_col in valid_num_cols[:6]:
            pdf.add_chart_image(_chart_hist_and_box(clean_df[num_col], num_col))

    # ==========================================================================
    # SEÇÃO 5: DISTRIBUIÇÃO DE VARIÁVEIS CATEGÓRICAS
    # ==========================================================================
    cat_cols = [
        c for c in get_categorical_columns(clean_df)
        if c not in {"Simulado", "Ano_Letivo"}
    ]
    if cat_cols:
        pdf.add_page()
        pdf.add_section_banner(
            "5",
            "Distribuicao de Variaveis Categoricas",
            "Frequencia absoluta e graficos das categorias identificadas na base.",
        )
        for target_cat in cat_cols[:4]:
            freq_df = (
                clean_df[target_cat]
                .fillna("(Ausente)")
                .astype(str)
                .value_counts()
                .head(15)
                .rename_axis("Categoria")
                .reset_index(name="Frequência")
            )
            pdf.add_styled_table(freq_df, col_widths=[130, 56], max_rows=15)
            pdf.add_chart_image(
                _chart_bar(
                    freq_df,
                    x_col="Categoria",
                    y_col="Frequência",
                    title=f"Frequencia por Categoria: {target_cat}",
                    orientation="v",
                )
            )

    # ==========================================================================
    # SEÇÃO 6: ANÁLISE COMPARATIVA POR GRUPOS (TURMAS / ESCOLAS)
    # ==========================================================================
    num_cols = [
        c for c in get_numeric_columns(clean_df)
        if c not in {"Ordem_Simulado", "Ano_Letivo"}
    ]
    if cat_cols and num_cols:
        pdf.add_page()
        val_col = num_cols[0]
        pdf.add_section_banner(
            "6",
            "Analise Comparativa por Grupos (Turmas / Categorias)",
            f"Desempenho medio e dispersao do indicador '{val_col}' por agrupamento.",
        )

        for group_col in cat_cols[:3]:
            grouped = (
                clean_df.groupby(group_col, dropna=False)[val_col]
                .agg(
                    Quantidade="count",
                    Média="mean",
                    Mediana="median",
                    **{"Desvio padrão": "std"},
                    Mínimo="min",
                    Máximo="max",
                )
                .reset_index()
                .rename(columns={group_col: "Grupo"})
            )
            pdf.add_styled_table(grouped, max_rows=25)
            pdf.add_chart_image(
                _chart_bar(
                    grouped.head(20),
                    x_col="Grupo",
                    y_col="Média",
                    title=f"Media de {val_col} por {group_col}",
                    orientation="v",
                )
            )

    # ==========================================================================
    # SEÇÃO 7: DIAGNÓSTICO DE QUALIDADE E COMPLETUDE DOS DADOS
    # ==========================================================================
    pdf.add_page()
    pdf.add_section_banner(
        "7",
        "Diagnostico de Qualidade e Completude dos Dados",
        "Tipagem de variaveis, valores distintos e percentual de preenchimento.",
    )
    quality_df = pd.DataFrame({
        "Coluna": list(clean_df.columns),
        "Tipo de dado": [
            DTYPE_LABELS_PT.get(str(clean_df[col].dtype), str(clean_df[col].dtype))
            for col in clean_df.columns
        ],
        "Valores ausentes": [int(clean_df[col].isna().sum()) for col in clean_df.columns],
        "Valores distintos": [int(clean_df[col].nunique(dropna=True)) for col in clean_df.columns],
        "Completude (%)": [round(clean_df[col].notna().mean() * 100, 2) for col in clean_df.columns],
    })
    pdf.add_styled_table(quality_df, col_widths=[56, 36, 32, 32, 30], max_rows=45)

    pdf.add_chart_image(
        _chart_bar(
            quality_df.head(25),
            x_col="Coluna",
            y_col="Completude (%)",
            title="Completude por Variavel (%)",
            orientation="v",
            val_range=(0, 100),
        )
    )

    pdf.add_macro_eixos_glossary("8")
    return bytes(pdf.output())