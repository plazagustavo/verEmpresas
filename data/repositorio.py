"""
Capa de persistencia de datos.

Contiene:
- RepositorioBase: interfaz abstracta
- RepositorioLocal: implementación JSON
- RepositorioSupabase: implementación con Supabase
"""

import json
import os
from abc import ABC, abstractmethod
from typing import List

from core.models import Empresa, Config
from supabase import create_client


# ─────────────────────────────────────────────────────────────────────────────
# Interfaz base 
# ─────────────────────────────────────────────────────────────────────────────

class RepositorioBase(ABC):

    @abstractmethod
    def cargar_empresas(self) -> List[Empresa]:
        ...

    @abstractmethod
    def guardar_empresas(self, empresas: List[Empresa]) -> None:
        ...

    @abstractmethod
    def cargar_config(self) -> Config:
        ...

    @abstractmethod
    def guardar_config(self, config: Config) -> None:
        ...


# ─────────────────────────────────────────────────────────────────────────────
# Implementación local (JSON)
# ─────────────────────────────────────────────────────────────────────────────

class RepositorioLocal(RepositorioBase):

    def __init__(self):
        user_dir = os.path.expanduser("~")
        app_dir = os.path.join(user_dir, ".gestor_empresas")

        if not os.path.exists(app_dir):
            try:
                os.makedirs(app_dir)
            except Exception:
                app_dir = os.getcwd()

        self._data_file = os.path.join(app_dir, "empresas_data.json")
        self._config_file = os.path.join(app_dir, "config.json")

    def cargar_empresas(self) -> List[Empresa]:
        try:
            if os.path.exists(self._data_file):
                with open(self._data_file, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                return [Empresa.from_dict(d) for d in raw]
        except Exception:
            pass
        return []

    def guardar_empresas(self, empresas: List[Empresa]) -> None:
        with open(self._data_file, "w", encoding="utf-8") as f:
            json.dump([e.to_dict() for e in empresas], f, ensure_ascii=False, indent=2)

    def cargar_config(self) -> Config:
        try:
            if os.path.exists(self._config_file):
                with open(self._config_file, "r", encoding="utf-8") as f:
                    return Config.from_dict(json.load(f))
        except Exception:
            pass
        return Config()

    def guardar_config(self, config: Config) -> None:
        try:
            with open(self._config_file, "w", encoding="utf-8") as f:
                json.dump(config.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception:
            pass


# ─────────────────────────────────────────────────────────────────────────────
# Implementación Supabase
# ─────────────────────────────────────────────────────────────────────────────

class RepositorioSupabase(RepositorioBase):

    def __init__(self, url: str, key: str):
        self._client = create_client(url, key)

    # ── Empresas ─────────────────────────────────────────

    def cargar_empresas(self) -> List[Empresa]:
        response = self._client.table("empresas").select("*").execute()
        data = response.data or []
        return [Empresa.from_dict(d) for d in data]

    def guardar_empresas(self, empresas: List[Empresa]) -> None:
        if not empresas:
            return

        nuevas = []
        existentes = []

        for e in empresas:
            d = e.to_dict()
            if d.get("id"):
                existentes.append(d)
            else:
                # Eliminar id si por alguna razón llegó vacío
                d.pop("id", None)
                nuevas.append(d)

        try:
            if existentes:
                self._client.table("empresas").upsert(existentes).execute()
            if nuevas:
                response = self._client.table("empresas").insert(nuevas).execute()
                # Actualizar los ids generados por Supabase en los objetos locales
                if response.data:
                    nuevas_con_id = [e for e in empresas if not e.id]
                    for empresa, datos in zip(nuevas_con_id, response.data):
                        empresa.id = datos["id"]
        except Exception as ex:
            print(f"❌ Error al guardar empresas: {ex}")
        
# En data/repositorio.py -> RepositorioSupabase
    def eliminar_empresa(self, empresa: Empresa) -> None:
        if not empresa.id:
            print("Error: Esta empresa no tiene un ID vinculado a Supabase.")
            return

        # Ejecuta el borrado en la base de datos
        self._client.table("empresas").delete().eq("id", empresa.id).execute()
        

    # ── Config ───────────────────────────────────────────

    def cargar_config(self) -> Config:
        response = self._client.table("config").select("*").limit(1).execute()
        data = response.data
        if data:
            return Config.from_dict(data[0])
        return Config()

    def guardar_config(self, config: Config) -> None:
        d = config.to_dict()

        if "id" in d and (d["id"] == 0 or d["id"] == "" or d["id"] is None):
            del d["id"]

        self._client.table("config").upsert(d).execute()