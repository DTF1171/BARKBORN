"""Genera `docs/GDD_BARKBORN.docx` a partir de `docs/GDD.md` sin dependencias.

El script usa únicamente la biblioteca estándar (`zipfile`, `re`, `struct`,
`xml.sax.saxutils`) para construir un paquete OOXML válido. Convierte títulos,
párrafos, listas, tablas, bloques de código, citas e imágenes Markdown en
contenido Word, e incrusta las capturas de `docs/screenshots/`.

Uso:
    py -3.13 tools/build_gdd_docx.py
"""

from __future__ import annotations

import re
import struct
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GDD_MD = PROJECT_ROOT / "docs" / "GDD.md"
OUTPUT = PROJECT_ROOT / "docs" / "GDD_BARKBORN.docx"

# 1 pulgada = 914400 EMU; 1 pulgada = 1440 twips.
EMU_PER_INCH = 914400
TWIPS_PER_INCH = 1440
CONTENT_WIDTH_TWIPS = 9026  # A4 con márgenes de 1 pulgada
MAX_IMAGE_WIDTH_IN = 6.0
TABLE_IMAGE_WIDTH_IN = 2.45

NS_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"

INLINE_RE = re.compile(
    r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|\*[^*\n]+?\*)"
)
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$")


# ---------------------------------------------------------------------------
# Utilidades de imagen
# ---------------------------------------------------------------------------
def image_size(path: Path) -> tuple[int, int]:
    """Devuelve (ancho, alto) de un PNG o JPEG leyendo su cabecera."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        width, height = struct.unpack(">II", data[16:24])
        return int(width), int(height)
    if data[:2] == b"\xff\xd8":
        index = 2
        while index + 9 < len(data):
            if data[index] != 0xFF:
                index += 1
                continue
            marker = data[index + 1]
            index += 2
            if marker in (0xD8, 0xD9):
                continue
            length = struct.unpack(">H", data[index : index + 2])[0]
            if marker in (
                0xC0,
                0xC1,
                0xC2,
                0xC3,
                0xC5,
                0xC6,
                0xC7,
                0xC9,
                0xCA,
                0xCB,
                0xCD,
                0xCE,
                0xCF,
            ):
                height, width = struct.unpack(">HH", data[index + 3 : index + 7])
                return int(width), int(height)
            index += max(1, length)
    return 800, 450


def image_type(data: bytes) -> str:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    return "jpeg"


# ---------------------------------------------------------------------------
# Constructor OOXML
# ---------------------------------------------------------------------------
class DocxBuilder:
    """Acumula cuerpo, imágenes y relaciones de un documento Word."""

    def __init__(self) -> None:
        self.body: list[str] = []
        self.media: list[tuple[str, bytes]] = []
        self.media_rels: list[tuple[str, str]] = []
        self._image_counter = 0
        self._docpr_counter = 0

    # -- runs ---------------------------------------------------------------
    @staticmethod
    def _run(
        text: str,
        bold: bool = False,
        italic: bool = False,
        code: bool = False,
        color: str | None = None,
        underline: bool = False,
        size: int | None = None,
        font: str | None = None,
        shading: str | None = None,
    ) -> str:
        props = []
        if font:
            props.append(
                f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
            )
        if bold:
            props.append("<w:b/><w:bCs/>")
        if italic:
            props.append("<w:i/><w:iCs/>")
        if underline:
            props.append('<w:u w:val="single"/>')
        if color:
            props.append(f'<w:color w:val="{color}"/>')
        if size:
            props.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
        if shading:
            props.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{shading}"/>')
        rpr = f"<w:rPr>{''.join(props)}</w:rPr>" if props else ""
        return (
            f"<w:r>{rpr}<w:t xml:space=\"preserve\">{escape(text)}</w:t></w:r>"
        )

    def _inline_runs(self, text: str, size: int | None = None) -> str:
        """Convierte Markdown inline en runs de Word."""
        pieces: list[str] = []
        position = 0
        for match in INLINE_RE.finditer(text):
            if match.start() > position:
                pieces.append(self._run(text[position : match.start()], size=size))
            token = match.group(0)
            if token.startswith("**") and token.endswith("**"):
                inner = token[2:-2]
                pieces.append(self._run(inner, bold=True, size=size))
            elif token.startswith("`") and token.endswith("`"):
                pieces.append(
                    self._run(
                        token[1:-1],
                        code=True,
                        font="Consolas",
                        color="B03A2E",
                        shading="F2F2F2",
                        size=size,
                    )
                )
            elif token.startswith("[") and "](" in token:
                label = token[1 : token.index("](")]
                # Enlaces internos: se muestra el texto, sin relación externa.
                pieces.append(
                    self._run(
                        label.replace("`", ""),
                        color="1F4E79",
                        underline=True,
                        size=size,
                    )
                )
            else:
                pieces.append(self._run(token[1:-1], italic=True, size=size))
            position = match.end()
        if position < len(text):
            pieces.append(self._run(text[position:], size=size))
        if not pieces:
            pieces.append(self._run(text, size=size))
        return "".join(pieces)

    # -- imágenes -----------------------------------------------------------
    def _register_image(self, path: Path) -> tuple[str, int, int]:
        data = path.read_bytes()
        kind = image_type(data)
        self._image_counter += 1
        filename = f"image{self._image_counter}.{kind}"
        self.media.append((filename, data))
        rid = f"rIdImg{self._image_counter}"
        self.media_rels.append((rid, f"media/{filename}"))
        width, height = image_size(path)
        return rid, width, height

    def _drawing(
        self,
        rid: str,
        width_px: int,
        height_px: int,
        max_width_in: float,
        name: str,
    ) -> str:
        if width_px <= 0 or height_px <= 0:
            width_px, height_px = 800, 450
        target_width = min(max_width_in, MAX_IMAGE_WIDTH_IN)
        cx = int(target_width * EMU_PER_INCH)
        cy = int(cx * height_px / width_px)
        self._docpr_counter += 1
        docpr = self._docpr_counter
        safe_name = escape(name, {'"': "&quot;"})
        return (
            "<w:r><w:drawing>"
            '<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/>'
            '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{docpr}" name="Imagen {docpr}" descr="{safe_name}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            f'<a:graphic><a:graphicData uri="{NS_PIC}">'
            '<pic:pic><pic:nvPicPr>'
            f'<pic:cNvPr id="{docpr}" name="{safe_name}"/>'
            '<pic:cNvPicPr/></pic:nvPicPr>'
            '<pic:blipFill><a:blip r:embed="' + rid + '"/>'
            '<a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            '<pic:spPr><a:xfrm><a:off x="0" y="0"/>'
            f'<a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>"
        )

    def _image_paragraph(
        self,
        alt: str,
        path: Path,
        max_width_in: float = MAX_IMAGE_WIDTH_IN,
        centered: bool = True,
    ) -> str:
        if not path.is_file():
            return self._paragraph(f"[Imagen no encontrada: {alt} — {path.name}]")
        rid, width, height = self._register_image(path)
        drawing = self._drawing(rid, width, height, max_width_in, alt or path.name)
        jc = '<w:jc w:val="center"/>' if centered else ""
        return (
            '<w:p><w:pPr><w:spacing w:before="80" w:after="120"/>'
            f"{jc}</w:pPr>{drawing}</w:p>"
        )

    # -- bloques ------------------------------------------------------------
    def _paragraph(
        self,
        text: str,
        style: str = "Normal",
        align: str | None = None,
        size: int | None = None,
        color: str | None = None,
        bold: bool = False,
        italic: bool = False,
        indent: int | None = None,
        space_before: int | None = None,
        space_after: int | None = None,
    ) -> str:
        ppr = [f'<w:pStyle w:val="{style}"/>']
        if align:
            ppr.append(f'<w:jc w:val="{align}"/>')
        if indent is not None:
            ppr.append(f'<w:ind w:left="{indent}"/>')
        if space_before is not None or space_after is not None:
            attrs = []
            if space_before is not None:
                attrs.append(f'w:before="{space_before}"')
            if space_after is not None:
                attrs.append(f'w:after="{space_after}"')
            ppr.append(f"<w:spacing {' '.join(attrs)}/>")
        runs = self._inline_runs(text, size=size)
        if bold or italic or color:
            # Reemplazo simple para títulos y citas: un único run formateado.
            runs = self._run(
                text, bold=bold, italic=italic, color=color, size=size
            )
        return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{runs}</w:p>"

    def add_heading(self, level: int, text: str) -> None:
        sizes = {1: 56, 2: 40, 3: 32, 4: 26, 5: 24, 6: 22}
        colors = {1: "17365D", 2: "1F4E79", 3: "2E75B6", 4: "3A6B8A"}
        size = sizes.get(level, 24)
        color = colors.get(level, "333333")
        before = {1: 0, 2: 320, 3: 240, 4: 200}.get(level, 160)
        after = 140
        ppr = (
            f'<w:pStyle w:val="Heading{min(level, 4)}"/>'
            f'<w:spacing w:before="{before}" w:after="{after}"/>'
            '<w:keepNext/>'
            f'<w:outlineLvl w:val="{level - 1}"/>'
        )
        run = self._run(text, bold=True, color=color, size=size)
        self.body.append(f"<w:p><w:pPr>{ppr}</w:pPr>{run}</w:p>")

    def add_paragraph(self, text: str) -> None:
        stripped = text.strip()
        if not stripped:
            return
        # Párrafo que solo contiene una imagen.
        only_image = IMAGE_RE.fullmatch(stripped)
        if only_image:
            alt, relative = only_image.groups()
            path = (GDD_MD.parent / relative).resolve()
            self.body.append(self._image_paragraph(alt, path))
            if alt:
                self.body.append(
                    self._paragraph(
                        alt,
                        align="center",
                        italic=True,
                        color="666666",
                        size=18,
                        space_after=160,
                    )
                )
            return
        self.body.append(self._paragraph(text))

    def add_bullet(self, text: str, ordered: bool = False, marker: str = "•") -> None:
        indent = 360
        ppr = (
            '<w:pStyle w:val="ListParagraph"/>'
            f'<w:ind w:left="{indent}" w:hanging="240"/>'
            '<w:spacing w:after="60"/>'
        )
        prefix = marker if not ordered else marker
        runs = self._run(f"{prefix} ", color="1F4E79", bold=True)
        runs += self._inline_runs(text)
        self.body.append(f"<w:p><w:pPr>{ppr}</w:pPr>{runs}</w:p>")

    def add_quote(self, text: str) -> None:
        ppr = (
            '<w:pStyle w:val="Quote"/>'
            '<w:ind w:left="420" w:right="240"/>'
            '<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="2E75B6"/></w:pBdr>'
            '<w:spacing w:before="80" w:after="120"/>'
        )
        run = self._run(text, italic=True, color="44546A", size=20)
        self.body.append(f"<w:p><w:pPr>{ppr}</w:pPr>{run}</w:p>")

    def add_code(self, lines: list[str]) -> None:
        ppr = (
            '<w:pStyle w:val="Code"/>'
            '<w:shd w:val="clear" w:color="auto" w:fill="F4F6F8"/>'
            '<w:spacing w:before="80" w:after="140" w:line="240" w:lineRule="auto"/>'
        )
        runs = []
        for index, line in enumerate(lines):
            if index:
                runs.append("<w:r><w:br/></w:r>")
            runs.append(self._run(line if line else " ", font="Consolas", size=18))
        self.body.append(f"<w:p><w:pPr>{ppr}</w:pPr>{''.join(runs)}</w:p>")

    def add_rule(self) -> None:
        ppr = (
            '<w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" '
            'w:color="BFBFBF"/></w:pBdr><w:spacing w:after="160"/></w:pPr>'
        )
        self.body.append(f"<w:p>{ppr}</w:p>")

    def _cell(self, text: str, width: int, header: bool = False) -> str:
        shading = '<w:shd w:val="clear" w:color="auto" w:fill="DCE6F1"/>' if header else ""
        tcpr = (
            f'<w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{shading}'
            '<w:vAlign w:val="center"/></w:tcPr>'
        )
        content = text.strip()
        image = IMAGE_RE.search(content)
        if image:
            alt, relative = image.groups()
            path = (GDD_MD.parent / relative).resolve()
            if path.is_file():
                inner = self._image_paragraph(
                    alt, path, max_width_in=TABLE_IMAGE_WIDTH_IN
                )
            else:
                inner = self._paragraph(f"[Imagen: {alt}]")
        else:
            inner = self._paragraph(
                content,
                size=19,
                bold=header,
                space_before=20,
                space_after=20,
            )
        return f"<w:tc>{tcpr}{inner}</w:tc>"

    def add_table(self, header: list[str], rows: list[list[str]]) -> None:
        columns = len(header) if header else (len(rows[0]) if rows else 1)
        columns = max(1, columns)
        # Reparte el ancho, dando algo más a la primera columna si es estrecha.
        base = CONTENT_WIDTH_TWIPS // columns
        widths = [base] * columns
        widths[-1] += CONTENT_WIDTH_TWIPS - sum(widths)
        if columns == 2:
            widths = [int(CONTENT_WIDTH_TWIPS * 0.38), 0]
            widths[1] = CONTENT_WIDTH_TWIPS - widths[0]

        borders = (
            "<w:tblBorders>"
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="9DB2C4"/>'
            '<w:left w:val="single" w:sz="6" w:space="0" w:color="9DB2C4"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="9DB2C4"/>'
            '<w:right w:val="single" w:sz="6" w:space="0" w:color="9DB2C4"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="C6D3DE"/>'
            '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="C6D3DE"/>'
            "</w:tblBorders>"
        )
        tblpr = (
            '<w:tblPr><w:tblW w:w="0" w:type="auto"/>'
            f"{borders}"
            '<w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar><w:top w:w="40" w:type="dxa"/>'
            '<w:left w:w="80" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/>'
            '<w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
            '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" '
            'w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
            "</w:tblPr>"
        )
        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        out = [f"<w:tbl>{tblpr}<w:tblGrid>{grid}</w:tblGrid>"]
        if header:
            cells = "".join(
                self._cell(value, widths[index], header=True)
                for index, value in enumerate(header)
            )
            out.append(f'<w:tr><w:trPr><w:tblHeader/></w:trPr>{cells}</w:tr>')
        for row in rows:
            padded = list(row)[:columns] + [""] * max(0, columns - len(row))
            cells = "".join(
                self._cell(value, widths[index], header=False)
                for index, value in enumerate(padded)
            )
            out.append(f"<w:tr>{cells}</w:tr>")
        out.append("</w:tbl>")
        self.body.append("".join(out))
        # Separación tras la tabla.
        self.body.append('<w:p><w:pPr><w:spacing w:after="80"/></w:pPr></w:p>')

    # -- serialización ------------------------------------------------------
    def _document_xml(self) -> str:
        sect = (
            "<w:sectPr>"
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
            'w:header="708" w:footer="708" w:gutter="0"/>'
            '<w:cols w:space="708"/>'
            '<w:docGrid w:linePitch="360"/>'
            "</w:sectPr>"
        )
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<w:document xmlns:w="{NS_W}" xmlns:r="{NS_R}" '
            f'xmlns:wp="{NS_WP}" xmlns:a="{NS_A}" xmlns:pic="{NS_PIC}">'
            "<w:body>"
            + "".join(self.body)
            + sect
            + "</w:body></w:document>"
        )

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Default Extension="png" ContentType="image/png"/>'
            '<Default Extension="jpeg" ContentType="image/jpeg"/>'
            '<Default Extension="jpg" ContentType="image/jpeg"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
            '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
            "</Types>"
        )
        root_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
            "</Relationships>"
        )
        doc_rels = [
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        ]
        for rid, target in self.media_rels:
            doc_rels.append(
                f'<Relationship Id="{rid}" '
                'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                f'Target="{target}"/>'
            )
        doc_rels.append("</Relationships>")
        core = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<cp:coreProperties '
            'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" '
            'xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            "<dc:title>BARKBORN — Documento de Diseño de Juego</dc:title>"
            "<dc:creator>Daniel Alberto Trujillo Franco y equipo BARKBORN</dc:creator>"
            "<dc:subject>IS623 Computación Gráfica — Proyecto Final</dc:subject>"
            "<dc:description>GDD de BARKBORN, run and gun 2D cartoon.</dc:description>"
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
            f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>'
            "</cp:coreProperties>"
        )
        app = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
            'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
            "<Application>BARKBORN GDD Builder</Application>"
            "<Company>Universidad Tecnológica de Pereira</Company>"
            "</Properties>"
        )

        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", root_rels)
            zf.writestr("word/document.xml", self._document_xml())
            zf.writestr("word/styles.xml", STYLES_XML)
            zf.writestr("word/_rels/document.xml.rels", "".join(doc_rels))
            zf.writestr("docProps/core.xml", core)
            zf.writestr("docProps/app.xml", app)
            for filename, data in self.media:
                zf.writestr(f"word/media/{filename}", data)


STYLES_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f'<w:styles xmlns:w="{NS_W}">'
    "<w:docDefaults><w:rPrDefault><w:rPr>"
    '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>'
    '<w:sz w:val="22"/><w:szCs w:val="22"/>'
    '<w:lang w:val="es-CO"/>'
    "</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>"
    '<w:spacing w:after="120" w:line="276" w:lineRule="auto"/>'
    "</w:pPr></w:pPrDefault></w:docDefaults>"
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    '<w:name w:val="Normal"/><w:qFormat/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>'
    '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/>'
    '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/>'
    '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading4"><w:name w:val="heading 4"/>'
    '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/></w:style>'
    '<w:style w:type="paragraph" w:styleId="ListParagraph">'
    '<w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Quote"><w:name w:val="Quote"/>'
    '<w:basedOn w:val="Normal"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Code"><w:name w:val="Code"/>'
    '<w:basedOn w:val="Normal"/></w:style>'
    "</w:styles>"
)


# ---------------------------------------------------------------------------
# Parser Markdown
# ---------------------------------------------------------------------------
def parse_markdown(text: str, builder: DocxBuilder) -> None:
    lines = text.splitlines()
    index = 0
    paragraph_buffer: list[str] = []
    in_code = False
    code_buffer: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph_buffer
        if paragraph_buffer:
            builder.add_paragraph(" ".join(part.strip() for part in paragraph_buffer))
            paragraph_buffer = []

    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()

        if in_code:
            if stripped.startswith("```"):
                builder.add_code(code_buffer)
                code_buffer = []
                in_code = False
            else:
                code_buffer.append(raw.rstrip())
            index += 1
            continue

        if stripped.startswith("```"):
            flush_paragraph()
            in_code = True
            index += 1
            continue

        # Tablas
        if (
            stripped.startswith("|")
            and index + 1 < len(lines)
            and TABLE_SEP_RE.match(lines[index + 1].strip())
        ):
            flush_paragraph()
            header = [
                cell.strip() for cell in stripped.strip("|").split("|")
            ]
            rows: list[list[str]] = []
            index += 2
            while index < len(lines) and lines[index].strip().startswith("|"):
                row = [
                    cell.strip()
                    for cell in lines[index].strip().strip("|").split("|")
                ]
                rows.append(row)
                index += 1
            builder.add_table(header, rows)
            continue

        if not stripped:
            flush_paragraph()
            index += 1
            continue

        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            flush_paragraph()
            builder.add_rule()
            index += 1
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            builder.add_heading(level, heading.group(2).strip())
            index += 1
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            quote_lines = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote_lines.append(lines[index].strip().lstrip(">").strip())
                index += 1
            builder.add_quote(" ".join(quote_lines))
            continue

        if stripped.startswith("- ") or stripped.startswith("* "):
            flush_paragraph()
            content = stripped[2:].strip()
            if content.lower().startswith("[x]"):
                content = "☑ " + content[3:].strip()
                builder.add_bullet(content, marker="")
            elif content.lower().startswith("[ ]"):
                content = "☐ " + content[3:].strip()
                builder.add_bullet(content, marker="")
            else:
                builder.add_bullet(content)
            index += 1
            continue

        ordered = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if ordered:
            flush_paragraph()
            builder.add_bullet(
                ordered.group(2).strip(), ordered=True, marker=f"{ordered.group(1)}."
            )
            index += 1
            continue

        paragraph_buffer.append(raw)
        index += 1

    flush_paragraph()
    if in_code and code_buffer:
        builder.add_code(code_buffer)


def main() -> int:
    if not GDD_MD.is_file():
        raise SystemExit(f"No se encontró {GDD_MD}")

    builder = DocxBuilder()
    parse_markdown(GDD_MD.read_text(encoding="utf-8"), builder)
    builder.save(OUTPUT)

    size_kb = OUTPUT.stat().st_size / 1024
    print(f"DOCX generado: {OUTPUT}")
    print(f"Tamaño: {size_kb:.1f} KB · imágenes incrustadas: {len(builder.media)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
