import csv
import os
import uuid
from io import BytesIO
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from audit.models import AuditEvent
from audit.services import audit_log
from programs.models import ProgramPrescription
from .models import ReportRequest
from tracking.models import AdherenceEvent, NRSRecord, ODIAssessment

def _patient_rows(patient):
    return {
        "nrs": list(NRSRecord.objects.filter(patient=patient).values("value", "recorded_at")),
        "odi": list(ODIAssessment.objects.filter(patient=patient).values("total_score", "recorded_at")),
        "adherence": list(AdherenceEvent.objects.filter(patient=patient).values("session_date", "recorded_at")),
        "program": ProgramPrescription.objects.filter(patient=patient, active=True).first(),
    }

def _write_pdf(report_request, output_path):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    y = 800
    data = _patient_rows(patient=report_request.patient)
    pdf.drawString(50, y, f"LBP Summary Report: {report_request.patient.ppid}")
    y -= 30
    if data["program"]:
        pdf.drawString(50, y, f"Program: {data['program'].title} | {data['program'].frequency_per_week}/week")
        y -= 20
    for section, rows in [("NRS", data["nrs"][:10]), ("ODI", data["odi"][:10]), ("Adherence", data["adherence"][:10])]:
        pdf.drawString(60, y, section)
        y -= 20
        for row in rows:
            pdf.drawString(60, y, str(row))
            y -= 15
            if y < 60:
                pdf.showPage()
                y = 800
    pdf.save()
    with open(output_path, "wb") as fh:
        fh.write(buffer.getvalue())

def _write_csv(report_request, output_path):
    data = _patient_rows(report_request.patient)
    with open(output_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["ppid", report_request.patient.ppid])
        writer.writerow([])
        writer.writerow(["NRS", "value", "recorded_at"])
        for row in data["nrs"]:
            writer.writerow(["NRS", row["value"], row["recorded_at"]])
        writer.writerow([])
        writer.writerow(["ODI", "total_score", "recorded_at"])
        for row in data["odi"]:
            writer.writerow(["ODI", row["total_score"], row["recorded_at"]])
        writer.writerow([])
        writer.writerow(["Adherence", "session_date", "recorded_at"])
        for row in data["adherence"]:
            writer.writerow(["ADHERENCE", row["session_date", row["recorded_at"]]])
        
@shared_task
def generate_report_task(report_request_id: int):
    request = ReportRequest.objects.get(id=report_request_id)
    request.status = ReportRequest.Status.PROGRESSING
    request.save(update_fields=["status"])
    export_dir = settings.REPORT_EXPORT_DIR
    os.makedirs(export_dir, exist_ok=True)
    extension = request.format.lower()
    output_path = os.path.join(export_dir, f"{request.patient.ppid}_{uuid.uuid4().hex}.{extension}")
    try:
        if request.format == ReportRequest.Format.PDF:
            _write_pdf(request, output_path)
        else:
            _write_csv(request, output_path)
        request.status = ReportRequest.Status.GENERATED
        request.file_path = output_path
        request.completed_at = timezone.now()
        request.save(update_fields=["status", "file_path", "completed_at"])
        audit_log(AuditEvent.EventType.REPORT_GENERATED, actor=request.requested_by, target_ppid=request.patient.ppid, metadata={"report_request_id": request.id})
    except Exception as exc:
        request.status = ReportRequest.Status.FAILED
        request.error_message = str(exc)
        request.completed_at = timezone.now()
        request.save(update_fields=["status", "error_message", "completed_at"])
        audit_log(AuditEvent.EventType.REPORT_FAILED, actor=request.requested_by, target_ppid=request.patient.ppid, status=AuditEvent.Status.FAILED, metadata={"report_request_id": request.id, "error": str(exc)})
        raise