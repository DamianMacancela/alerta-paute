import os
import secrets
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db, firms
from .clasificador import clasificar

# Zona permitida (Azuay y alrededores). Rechaza coordenadas fuera de la región.
LAT_MIN, LAT_MAX = -3.6, -2.4
LNG_MIN, LNG_MAX = -79.6, -78.3

app = FastAPI(title="Alerta Paute")
db.iniciar()
STATIC = Path(__file__).parent / "static"

_intentos: dict[str, deque] = defaultdict(deque)


def limitar(request: Request, max_reportes: int = 5, ventana: int = 600):
    """Límite simple por IP: 5 reportes cada 10 min (frena el spam)."""
    ip = request.client.host if request.client else "?"
    ahora = time.time()
    cola = _intentos[ip]
    while cola and ahora - cola[0] > ventana:
        cola.popleft()
    if len(cola) >= max_reportes:
        raise HTTPException(429, "Demasiados reportes. Intenta en unos minutos.")
    cola.append(ahora)


def exigir_tecnico(x_token: str = Header(default="")):
    esperado = os.getenv("ADMIN_TOKEN", "")
    if not esperado or not secrets.compare_digest(x_token, esperado):
        raise HTTPException(403, "No autorizado")


class ReporteIn(BaseModel):
    tipo: Literal["incendio", "deslizamiento", "otro"] = "otro"
    descripcion: str = Field(min_length=10, max_length=600)
    lat: float
    lng: float


class DecisionIn(BaseModel):
    decision: Literal["validar", "rechazar"]
    nivel: Optional[Literal["alto", "medio", "bajo"]] = None
    nota: str = Field(default="", max_length=300)
    tecnico: str = Field(default="tecnico", max_length=60)


@app.post("/api/reportes", status_code=201)
def crear_reporte(r: ReporteIn, _=Depends(limitar)):
    if not (LAT_MIN <= r.lat <= LAT_MAX and LNG_MIN <= r.lng <= LNG_MAX):
        raise HTTPException(422, "La ubicación está fuera de la zona de cobertura.")
    c = clasificar(r.descripcion, r.tipo)
    with db.conexion() as con:
        cur = con.execute(
            "INSERT INTO reportes (tipo,descripcion,lat,lng,nivel,confianza,resumen,metodo)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (c["tipo"], r.descripcion, r.lat, r.lng, c["nivel"], c["confianza"],
             c["resumen"], c["metodo"]))
    return {"id": cur.lastrowid,
            "mensaje": "Reporte recibido. Un técnico lo revisará antes de publicarlo. "
                       "Si hay peligro inmediato, llama al ECU 911."}


@app.get("/api/alertas")
def alertas():
    """Solo alertas VALIDADAS por una persona, últimas 72 h. Sin datos personales."""
    with db.conexion() as con:
        filas = con.execute(
            "SELECT id,creado,tipo,nivel,resumen,lat,lng FROM reportes "
            "WHERE estado='validada' AND creado >= datetime('now','-72 hours') "
            "ORDER BY creado DESC LIMIT 200").fetchall()
    return [dict(f) for f in filas]


@app.get("/api/focos")
def focos_calor():
    return firms.focos()


@app.get("/api/panel/reportes", dependencies=[Depends(exigir_tecnico)])
def panel_listar(estado: Literal["pendiente", "validada", "rechazada"] = "pendiente"):
    with db.conexion() as con:
        filas = con.execute(
            "SELECT * FROM reportes WHERE estado=? ORDER BY creado DESC LIMIT 200",
            (estado,)).fetchall()
    return [dict(f) for f in filas]


@app.post("/api/panel/reportes/{rid}/decision", dependencies=[Depends(exigir_tecnico)])
def panel_decidir(rid: int, d: DecisionIn):
    estado = "validada" if d.decision == "validar" else "rechazada"
    with db.conexion() as con:
        fila = con.execute("SELECT id,nivel FROM reportes WHERE id=?", (rid,)).fetchone()
        if not fila:
            raise HTTPException(404, "Reporte no existe")
        con.execute(
            "UPDATE reportes SET estado=?, nivel=?, nota=?, validado_por=?,"
            " validado_en=datetime('now') WHERE id=?",
            (estado, d.nivel or fila["nivel"], d.nota, d.tecnico, rid))
    return {"id": rid, "estado": estado}


@app.get("/panel")
def panel():
    return FileResponse(STATIC / "panel.html")


app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")
