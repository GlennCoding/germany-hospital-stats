from ingestion.hospital_report.types.dto import *

def dto_class_for_year(year: int):
    if year <= 2010:
        return HospitalReportDTOV1
    if year <= 2013:
        return HospitalReportDTOV2
    if year <= 2016:
        return HospitalReportDTOV3
    if year <= 2018:
        return HospitalReportDTOV4
    return HospitalReportDTOV5
