# Gestor de Empresas

Sistema de gestión de empresas con seguimiento de vencimientos, conectado a Supabase.

## Estructura del proyecto

```
gestor_empresas/
│
├── main.py                  ← Punto de entrada
├── config.py                ← Lee las credenciales del .env
├── requirements.txt         ← Dependencias
│
├── core/
│   ├── models.py            ← Modelos de datos: Empresa, Config
│   ├── excel_parser.py      ← Lectura de archivos Excel
│   └── exportar_pdf.py      ← Generación de PDF
│
├── data/
│   └── repositorio.py       ← Conexión con Supabase
│
└── ui/
    ├── app.py               ← Interfaz principal
    └── dialogs.py           ← Ventanas emergentes
```

## Requisitos

- Python 3.10+
- Archivo `.env` con las credenciales de Supabase

## Instalación

Doble clic en `dependencias.bat` y listo.

O manualmente:

```bash
pip install -r requirements.txt
```

Si ya conectaste la base de datos solo tenes que ejecutar el main.py

## Configuración

Crear un archivo `.env` en la raíz del proyecto con las siguientes variables:

```
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu_clave
```

## Esquema de tabla en Supabase

```sql
create table empresas (
  id                uuid primary key default gen_random_uuid(),
  empresa           text not null,
  localidad         text,
  mes               text,
  fecha_vencimiento text,
  completado        boolean default false,
  cuit              text,
  contrato          text,
  domicilio         text,
  provincia         text,
  telefono          text,
  contacto          text,
  email             text,
  examenes          jsonb,
  total_empleados   integer,
  updated_at        timestamptz default now()
);
```