"""
Modelos de datos del sistema.
Representan las entidades principales: Empresa y Config.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional


@dataclass
class Empresa:
    """Representa una empresa cargada desde un Excel."""
    id: Optional[str] = None  # UUID de Supabase

    empresa: str = ""
    localidad: str = ""
    mes: str = ""
    fecha_vencimiento: str = ""
    completado: bool = False
    cuit: str = ""
    contrato: str = ""
    domicilio: str = ""
    provincia: str = ""
    telefono: str = ""
    contacto: str = ""
    email: str = ""
    examenes: List[Tuple[int, str]] = field(default_factory=list)
    total_empleados: int = 0

    def to_dict(self) -> dict:
        data = {
            "empresa": self.empresa,
            "localidad": self.localidad,
            "mes": self.mes,
            "fecha_vencimiento": self.fecha_vencimiento,
            "completado": self.completado,
            "cuit": self.cuit,
            "contrato": self.contrato,
            "domicilio": self.domicilio,
            "provincia": self.provincia,
            "telefono": self.telefono,
            "contacto": self.contacto,
            "email": self.email,
            "examenes": self.examenes,
            "total_empleados": self.total_empleados,
        }

        # solo incluir id si existe (para update)
        if self.id:
            data["id"] = self.id

        return data

    @classmethod
    def from_dict(cls, d: dict) -> "Empresa":
        return cls(
            id=d.get("id"),  # 🔥 ahora lo guardamos
            empresa=d.get("empresa", ""),
            localidad=d.get("localidad", ""),
            mes=d.get("mes", ""),
            fecha_vencimiento=d.get("fecha_vencimiento", ""),
            completado=d.get("completado", False),
            cuit=d.get("cuit", ""),
            contrato=d.get("contrato", ""),
            domicilio=d.get("domicilio", ""),
            provincia=d.get("provincia", ""),
            telefono=d.get("telefono", ""),
            contacto=d.get("contacto", ""),
            email=d.get("email", ""),
            examenes=d.get("examenes", []),
            total_empleados=d.get("total_empleados", 0),
        )


@dataclass
class Config:
    """Configuración de lectura de Excel y preferencias de la app."""
    col_empresa: str = "H"
    col_localidad: str = "K"
    fila_inicio: int = 2
    evitar_duplicados: bool = True

    def to_dict(self) -> dict:
        return {
            "col_empresa": self.col_empresa,
            "col_localidad": self.col_localidad,
            "fila_inicio": self.fila_inicio,
            "evitar_duplicados": self.evitar_duplicados,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Config":
        return cls(
            col_empresa=d.get("col_empresa", "H"),
            col_localidad=d.get("col_localidad", "K"),
            fila_inicio=d.get("fila_inicio", 2),
            evitar_duplicados=d.get("evitar_duplicados", True),
        )