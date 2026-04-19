"""报告导出路由"""
import io
from datetime import datetime

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.image import Image
from app.models.detection import Detection
from app.models.field import Field
from app.models.user import User
from app.core.deps import get_current_user
from app.utils.response import error

router = APIRouter(prefix="/reports", tags=["报告导出"])


def _generate_detection_pdf(image: Image, detections: list, username: str) -> io.BytesIO:
    """生成单张图片检测报告 PDF"""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    elements = []

    # 尝试注册中文字体（Windows 系统）
    try:
        pdfmetrics.registerFont(TTFont("SimSun", "C:/Windows/Fonts/simsun.ttc"))
        cn_font = "SimSun"
    except Exception:
        cn_font = "Helvetica"

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCN", parent=styles["Title"], fontName=cn_font, fontSize=18)
    normal_style = ParagraphStyle("NormalCN", parent=styles["Normal"], fontName=cn_font, fontSize=11)

    # 标题
    elements.append(Paragraph("棉花田杂草检测报告", title_style))
    elements.append(Spacer(1, 10 * mm))

    # 基本信息
    info_text = f"""
    图像ID: {image.id}<br/>
    上传时间: {image.upload_time}<br/>
    检测状态: {image.status}<br/>
    检出杂草数: {len(detections)}<br/>
    操作用户: {username}<br/>
    报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    elements.append(Paragraph(info_text, normal_style))
    elements.append(Spacer(1, 8 * mm))

    # 检测结果表格
    if detections:
        elements.append(Paragraph("检测结果明细", normal_style))
        elements.append(Spacer(1, 4 * mm))

        table_data = [["序号", "杂草类别", "置信度", "位置(X,Y)", "尺寸(W,H)"]]
        for i, d in enumerate(detections, 1):
            table_data.append([
                str(i),
                d.class_name,
                f"{d.confidence:.2%}",
                f"({d.bbox_x:.1f}, {d.bbox_y:.1f})",
                f"({d.bbox_w:.1f}, {d.bbox_h:.1f})",
            ])

        table = Table(table_data, colWidths=[40, 120, 80, 100, 100])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4CAF50")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), cn_font),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F5F5")]),
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("未检测到杂草", normal_style))

    doc.build(elements)
    buf.seek(0)
    return buf


@router.get("/detection/{image_id}")
def export_detection_report(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """导出单张图片检测报告 PDF"""
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        return error("图片不存在", 404)
    if image.user_id != current_user.id and current_user.role != "admin":
        return error("无权限", 403)

    detections = db.query(Detection).filter(Detection.image_id == image_id).all()

    pdf_buf = _generate_detection_pdf(image, detections, current_user.username)

    return StreamingResponse(
        pdf_buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=detection_report_{image_id}.pdf"},
    )


@router.get("/field/{field_id}")
def export_field_report(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """导出地块汇总报告 PDF"""
    field = db.query(Field).filter(Field.id == field_id, Field.user_id == current_user.id).first()
    if not field:
        return error("地块不存在", 404)

    # 查询该地块下所有图像的检测统计
    images = db.query(Image).filter(Image.field_id == field_id, Image.user_id == current_user.id).all()
    image_ids = [img.id for img in images]

    # 杂草种类分布
    weed_stats = []
    if image_ids:
        weed_stats = (
            db.query(Detection.class_name, func.count(Detection.id).label("count"))
            .filter(Detection.image_id.in_(image_ids))
            .group_by(Detection.class_name)
            .all()
        )

    # 生成 PDF
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    elements = []

    try:
        pdfmetrics.registerFont(TTFont("SimSun", "C:/Windows/Fonts/simsun.ttc"))
        cn_font = "SimSun"
    except Exception:
        cn_font = "Helvetica"

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCN", parent=styles["Title"], fontName=cn_font, fontSize=18)
    normal_style = ParagraphStyle("NormalCN", parent=styles["Normal"], fontName=cn_font, fontSize=11)

    elements.append(Paragraph("地块杂草汇总报告", title_style))
    elements.append(Spacer(1, 10 * mm))

    info_text = f"""
    地块名称: {field.name}<br/>
    位置: {field.location or '未设置'}<br/>
    面积: {field.area or '未设置'} 亩<br/>
    作物类型: {field.crop_type}<br/>
    总图像数: {len(images)}<br/>
    报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    elements.append(Paragraph(info_text, normal_style))
    elements.append(Spacer(1, 8 * mm))

    if weed_stats:
        elements.append(Paragraph("杂草种类分布统计", normal_style))
        elements.append(Spacer(1, 4 * mm))

        table_data = [["杂草类别", "检出次数"]]
        total = 0
        for row in weed_stats:
            table_data.append([row.class_name, str(row.count)])
            total += row.count
        table_data.append(["合计", str(total)])

        table = Table(table_data, colWidths=[200, 100])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2196F3")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), cn_font),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E3F2FD")),
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph("暂无检测数据", normal_style))

    doc.build(elements)
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=field_report_{field_id}.pdf"},
    )
