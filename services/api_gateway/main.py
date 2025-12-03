from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import os
from typing import Optional

app = FastAPI(
    title="API Gateway - Sistema Gestión TI",
    description="Gateway unificado para todos los microservicios",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# URLs de los servicios
SERVICES = {
    "equipos": os.getenv("EQUIPOS_SERVICE_URL", "http://equipos-service:8001"),
    "proveedores": os.getenv("PROVEEDORES_SERVICE_URL", "http://proveedores-service:8002"),
    "mantenimiento": os.getenv("MANTENIMIENTO_SERVICE_URL", "http://mantenimiento-service:8003"),
    "reportes": os.getenv("REPORTES_SERVICE_URL", "http://reportes-service:8004"),
    "agents": os.getenv("AGENT_SERVICE_URL", "http://agent-service:8005"),
}

@app.get("/")
async def root():
    return {
        "message": "API Gateway - Sistema de Gestión TI",
        "version": "1.0.0",
        "services": list(SERVICES.keys())
    }

@app.get("/health")
async def health_check():
    """Verifica el estado de todos los servicios"""
    status = {}
    async with httpx.AsyncClient(timeout=5.0) as client:
        for service_name, service_url in SERVICES.items():
            try:
                response = await client.get(f"{service_url}/health")
                status[service_name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "code": response.status_code
                }
            except Exception as e:
                status[service_name] = {
                    "status": "unreachable",
                    "error": str(e)
                }
    
    all_healthy = all(s["status"] == "healthy" for s in status.values())
    return {
        "gateway": "healthy",
        "services": status,
        "overall": "healthy" if all_healthy else "degraded"
    }

@app.api_route("/api/{service}/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_request(service: str, path: str, request: Request):
    """Proxy para redirigir peticiones a los microservicios"""
    
    if service not in SERVICES:
        raise HTTPException(status_code=404, detail=f"Servicio '{service}' no encontrado")
    
    service_url = SERVICES[service]
    target_url = f"{service_url}/{path}"
    
    # Obtener el cuerpo de la petición si existe
    body = None
    if request.method in ["POST", "PUT", "PATCH"]:
        body = await request.body()
    
    # Obtener parámetros de query
    query_params = dict(request.query_params)
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=request.method,
                url=target_url,
                content=body,
                params=query_params,
                headers={k: v for k, v in request.headers.items() 
                        if k.lower() not in ['host', 'content-length']}
            )
            
            return JSONResponse(
                content=response.json() if response.text else {},
                status_code=response.status_code
            )
    
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail=f"Timeout al conectar con {service}")
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail=f"No se pudo conectar con {service}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)