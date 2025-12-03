from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
import psycopg2
from psycopg2.extras import RealDictCursor
import os

app = FastAPI(title="Mantenimiento Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuración de base de datos
DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "postgres"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "database": os.getenv("POSTGRES_DB", "ti_management"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "postgres123")
}

def get_db_connection():
    """Crear conexión a la base de datos"""
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)

# Modelos Pydantic
class MantenimientoCreate(BaseModel):
    equipo_id: int
    tipo: str
    fecha_programada: date
    costo: Optional[float] = None
    proveedor_id: Optional[int] = None
    tecnico: Optional[str] = None
    descripcion: Optional[str] = None
    observaciones: Optional[str] = None

class MantenimientoUpdate(BaseModel):
    tipo: Optional[str] = None
    fecha_programada: Optional[date] = None
    fecha_realizada: Optional[date] = None
    costo: Optional[float] = None
    proveedor_id: Optional[int] = None
    tecnico: Optional[str] = None
    estado: Optional[str] = None
    descripcion: Optional[str] = None
    observaciones: Optional[str] = None

@app.get("/")
def root():
    return {"service": "Mantenimiento Service", "status": "running"}

@app.get("/health")
def health():
    try:
        conn = get_db_connection()
        conn.close()
        return {"status": "healthy"}
    except:
        return {"status": "unhealthy"}

@app.get("/mantenimientos")
def get_mantenimientos(
    skip: int = 0,
    limit: int = 100,
    estado: Optional[str] = None,
    equipo_id: Optional[int] = None
):
    """Obtener lista de mantenimientos"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        query = """
            SELECT m.*, e.nombre as equipo_nombre, e.codigo as equipo_codigo,
                   p.nombre as proveedor_nombre
            FROM mantenimientos m
            LEFT JOIN equipos e ON m.equipo_id = e.id
            LEFT JOIN proveedores p ON m.proveedor_id = p.id
            WHERE 1=1
        """
        params = []
        
        if estado:
            query += " AND m.estado = %s"
            params.append(estado)
        
        if equipo_id:
            query += " AND m.equipo_id = %s"
            params.append(equipo_id)
        
        query += " ORDER BY m.fecha_programada DESC LIMIT %s OFFSET %s"
        params.extend([limit, skip])
        
        cur.execute(query, params)
        mantenimientos = cur.fetchall()
        
        conn.close()
        return mantenimientos
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/mantenimientos/{mantenimiento_id}")
def get_mantenimiento(mantenimiento_id: int):
    """Obtener un mantenimiento específico"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT m.*, e.nombre as equipo_nombre, e.codigo as equipo_codigo,
                   p.nombre as proveedor_nombre
            FROM mantenimientos m
            LEFT JOIN equipos e ON m.equipo_id = e.id
            LEFT JOIN proveedores p ON m.proveedor_id = p.id
            WHERE m.id = %s
        """, (mantenimiento_id,))
        
        mantenimiento = cur.fetchone()
        conn.close()
        
        if not mantenimiento:
            raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
        
        return mantenimiento
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/mantenimientos", status_code=201)
def create_mantenimiento(mantenimiento: MantenimientoCreate):
    """Crear nuevo mantenimiento"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO mantenimientos 
            (equipo_id, tipo, fecha_programada, costo, proveedor_id, tecnico, 
             descripcion, observaciones, estado)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'programado')
            RETURNING *
        """, (
            mantenimiento.equipo_id,
            mantenimiento.tipo,
            mantenimiento.fecha_programada,
            mantenimiento.costo,
            mantenimiento.proveedor_id,
            mantenimiento.tecnico,
            mantenimiento.descripcion,
            mantenimiento.observaciones
        ))
        
        nuevo_mantenimiento = cur.fetchone()
        conn.commit()
        conn.close()
        
        return nuevo_mantenimiento
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/mantenimientos/{mantenimiento_id}")
def update_mantenimiento(mantenimiento_id: int, mantenimiento: MantenimientoUpdate):
    """Actualizar mantenimiento"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Construir query dinámicamente
        updates = []
        params = []
        
        if mantenimiento.tipo is not None:
            updates.append("tipo = %s")
            params.append(mantenimiento.tipo)
        
        if mantenimiento.fecha_programada is not None:
            updates.append("fecha_programada = %s")
            params.append(mantenimiento.fecha_programada)
        
        if mantenimiento.fecha_realizada is not None:
            updates.append("fecha_realizada = %s")
            params.append(mantenimiento.fecha_realizada)
        
        if mantenimiento.costo is not None:
            updates.append("costo = %s")
            params.append(mantenimiento.costo)
        
        if mantenimiento.proveedor_id is not None:
            updates.append("proveedor_id = %s")
            params.append(mantenimiento.proveedor_id)
        
        if mantenimiento.tecnico is not None:
            updates.append("tecnico = %s")
            params.append(mantenimiento.tecnico)
        
        if mantenimiento.estado is not None:
            updates.append("estado = %s")
            params.append(mantenimiento.estado)
        
        if mantenimiento.descripcion is not None:
            updates.append("descripcion = %s")
            params.append(mantenimiento.descripcion)
        
        if mantenimiento.observaciones is not None:
            updates.append("observaciones = %s")
            params.append(mantenimiento.observaciones)
        
        if not updates:
            raise HTTPException(status_code=400, detail="No hay datos para actualizar")
        
        query = f"UPDATE mantenimientos SET {', '.join(updates)} WHERE id = %s RETURNING *"
        params.append(mantenimiento_id)
        
        cur.execute(query, params)
        mantenimiento_actualizado = cur.fetchone()
        
        if not mantenimiento_actualizado:
            raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
        
        conn.commit()
        conn.close()
        
        return mantenimiento_actualizado
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/mantenimientos/{mantenimiento_id}")
def delete_mantenimiento(mantenimiento_id: int):
    """Eliminar mantenimiento"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM mantenimientos WHERE id = %s RETURNING id", (mantenimiento_id,))
        deleted = cur.fetchone()
        
        if not deleted:
            raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
        
        conn.commit()
        conn.close()
        
        return {"message": "Mantenimiento eliminado correctamente"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/mantenimientos/stats/costos")
def get_costos_stats():
    """Obtener estadísticas de costos de mantenimiento"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT 
                COUNT(*) as total_mantenimientos,
                SUM(costo) as costo_total,
                AVG(costo) as costo_promedio,
                MAX(costo) as costo_maximo,
                MIN(costo) as costo_minimo
            FROM mantenimientos
            WHERE costo IS NOT NULL
        """)
        
        stats = cur.fetchone()
        conn.close()
        
        return stats
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)