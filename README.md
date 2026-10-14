# Alerta Paute

Alerta temprana comunitaria de incendios forestales y deslizamientos.
**Flujo:** ciudadano reporta → IA sugiere tipo/nivel → **técnico valida** → se publica en el mapa.
La IA nunca publica ni decide evacuaciones.

## 1. Ejecutar en tu PC (10 min)

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # edita ADMIN_TOKEN (obligatorio)
export $(grep -v '^#' .env | xargs)   # Windows: define las variables a mano
uvicorn app.main:app --reload
```

- Ciudadanos: http://localhost:8000
- Técnicos: http://localhost:8000/panel (clave = `ADMIN_TOKEN`)
- Pruebas: `python -m pytest -q`

## 2. Activar la IA (opcional)

Define `ANTHROPIC_API_KEY`. Sin clave, funciona con reglas (útil como respaldo y para comparar precisión).

## 3. Focos de calor NASA (opcional)

Pide una clave gratuita `MAP_KEY` en NASA FIRMS y ponla en `FIRMS_MAP_KEY`.
Verifica el formato de la API en su documentación oficial antes de la demo.

## 4. Publicar en internet

| Opción | Pasos | Nota |
|---|---|---|
| Render / Railway / Fly.io | Sube el repo a GitHub, crea un servicio web con comando `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, define las variables de entorno | SQLite se borra en algunos planes gratuitos: usa disco persistente o Postgres |
| VPS propio | Docker o systemd + Nginx con HTTPS (Let's Encrypt) | Más control; exige mantenimiento |

Antes de abrirlo al público: HTTPS obligatorio, `ADMIN_TOKEN` largo y aleatorio, y `.env` fuera de Git.

## 5. Privacidad (LOPDP)

- No se pide nombre, teléfono ni correo.
- El mapa público solo muestra resumen, tipo, nivel y ubicación de reportes validados.
- Define un plazo de conservación (ej. borrar reportes a los 90 días) y un responsable del tratamiento.
- Publica un aviso de privacidad breve en la página.

## 6. Piloto (semanas 5-6)

1. Entrega el enlace a 10-15 personas (junta parroquial, bomberos, floricultores).
2. Un técnico del GAD prueba el panel con reportes reales y simulados.
3. Mide: minutos entre reporte y validación; coincidencia entre sugerencia de IA y decisión humana; utilidad percibida (encuesta de 3 preguntas).
4. Registra qué falló y qué cambiaste (evidencia de iteración para el MVP).

## Limitaciones conocidas

- Sin autenticación de ciudadanos: el límite por IP frena spam básico, no ataques coordinados.
- Un solo token de técnico compartido: para producción, usar cuentas individuales.
- No reemplaza al ECU 911 ni a los canales oficiales de gestión de riesgos.
