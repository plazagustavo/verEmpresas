"""
Lógica de parseo de archivos Excel.
Extrae datos de empresa, empleados y exámenes.
Sin dependencias de UI.
"""

from typing import List, Tuple, Dict
import pandas as pd
import openpyxl


def clean_value(val) -> str:
    """Limpia y valida un valor extraído del DataFrame."""
    if pd.isna(val):
        return ""
    val_str = str(val).strip()
    if val_str.lower() in ["nan", "none", "", "n/a"]:
        return ""
    return val_str


def extract_company_data(df_with_header: pd.DataFrame) -> Dict[str, str]:
    """
    Extrae datos de la empresa usando posiciones fijas de columna.
    Recibe un DataFrame CON header (pd.read_excel normal).
    Retorna un dict con los campos de la empresa.
    """
    defaults = {
        "empresa": "",
        "cuit": "",
        "contrato": "",
        "domicilio": "",
        "localidad": "",
        "provincia": "",
        "telefono": "",
        "email": "",
    }

    if len(df_with_header) == 0:
        return defaults

    df = df_with_header
    result = defaults.copy()

    column_map = {
        "empresa":    (7,  len(df.columns) > 7),
        "cuit":       (1,  len(df.columns) > 1),
        "contrato":   (6,  len(df.columns) > 6),
        "domicilio":  (9,  len(df.columns) > 9),
        "localidad":  (16, len(df.columns) > 16),
        "provincia":  (11, len(df.columns) > 11),
        "telefono":   (14, len(df.columns) > 14),
        "email":      (8,  len(df.columns) > 8),
    }

    for field, (col_idx, has_col) in column_map.items():
        if has_col and len(df) > 0:
            result[field] = clean_value(df.iloc[0, col_idx])

    return result


def count_unique_employees(df_no_header: pd.DataFrame) -> int:
    """
    Cuenta empleados únicos por CUIL.
    Recibe un DataFrame SIN header (pd.read_excel con header=None).
    """
    CUIL_COL = 2
    unique_cuils = set()

    for i in range(1, len(df_no_header)):
        try:
            if CUIL_COL < len(df_no_header.columns):
                cuil_value = df_no_header.iloc[i, CUIL_COL]
                cuil = str(cuil_value).strip() if pd.notna(cuil_value) else ""
                if cuil and cuil.lower() != "cuil" and len(cuil) > 5:
                    unique_cuils.add(cuil)
        except Exception:
            continue

    return len(unique_cuils)


def extract_exams_summary(df_no_header: pd.DataFrame) -> List[Tuple[int, str]]:
    """
    Extrae el resumen de exámenes agrupado por tipo.
    Recibe un DataFrame SIN header.
    Retorna lista de (cantidad, tipo_examen) ordenada de mayor a menor.
    """
    CUIL_COL = 2
    DESC_COL = 4
    exam_count: Dict[str, int] = {}

    for i in range(1, len(df_no_header)):
        try:
            if CUIL_COL < len(df_no_header.columns) and DESC_COL < len(df_no_header.columns):
                cuil_value = df_no_header.iloc[i, CUIL_COL]
                cuil = str(cuil_value).strip() if pd.notna(cuil_value) else ""

                desc_value = df_no_header.iloc[i, DESC_COL]
                descripcion = str(desc_value).strip() if pd.notna(desc_value) else ""

                if cuil and cuil.lower() != "cuil" and len(cuil) > 5 and descripcion:
                    exam_count[descripcion] = exam_count.get(descripcion, 0) + 1
        except Exception:
            continue

    exams_list = [(count, exam) for exam, count in exam_count.items()]
    exams_list.sort(key=lambda x: x[0], reverse=True)
    return exams_list


def parse_excel_file(
    filepath: str,
    col_empresa: str,
    col_localidad: str,
    fila_inicio: int,
    empresas_existentes: set,
    evitar_duplicados: bool,
) -> Tuple[List[dict], str]:
    """
    Procesa un archivo Excel completo y retorna una lista de dicts de empresa
    junto con un mensaje de resumen.

    Retorna:
        (lista_de_dicts_empresa, mensaje_resumen)
    """
    df_with_header = pd.read_excel(filepath)
    df_no_header = pd.read_excel(filepath, header=None)

    company_data = extract_company_data(df_with_header)
    exams_summary = extract_exams_summary(df_no_header)
    total_empleados = count_unique_employees(df_no_header)

    wb = openpyxl.load_workbook(filepath)
    ws = wb.active

    col_emp_idx = openpyxl.utils.column_index_from_string(col_empresa)
    col_loc_idx = openpyxl.utils.column_index_from_string(col_localidad)

    nuevas: List[dict] = []
    seen = set(empresas_existentes)  # copia local para no mutar el original

    for row in range(fila_inicio, ws.max_row + 1):
        empresa_val = ws.cell(row, col_emp_idx).value
        localidad_val = ws.cell(row, col_loc_idx).value

        if not empresa_val or not str(empresa_val).strip():
            continue

        empresa_str = str(empresa_val).strip()
        localidad_str = str(localidad_val).strip() if localidad_val else "N/A"
        key = empresa_str.lower()

        if evitar_duplicados and key in seen:
            continue

        nuevas.append({
            "empresa": empresa_str,
            "localidad": localidad_str,
            "mes": "",
            "fecha_vencimiento": "",
            "completado": False,
            "cuit": company_data.get("cuit", ""),
            "contrato": company_data.get("contrato", ""),
            "domicilio": company_data.get("domicilio", ""),
            "provincia": company_data.get("provincia", ""),
            "telefono": company_data.get("telefono", ""),
            "contacto": "",
            "email": company_data.get("email", ""),
            "examenes": exams_summary,
            "total_empleados": total_empleados,
        })
        seen.add(key)

    total_examenes = sum(c for c, _ in exams_summary)
    resumen = (
        f"{len(nuevas)} empresas · {total_empleados} empleados · "
        f"{len(exams_summary)} tipos de exámenes ({total_examenes} total)"
    )

    return nuevas, resumen
