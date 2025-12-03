# 🖥️ Sistema de Gestión de Equipos de TI - Universidad

Sistema integral de gestión de inventario y mantenimiento de equipos tecnológicos basado en microservicios.

## 📋 Características Principales

- ✅ **Gestión de Inventario**: Control completo de equipos de TI
- ✅ **Mantenimientos**: Programación y seguimiento de mantenimientos
- ✅ **Proveedores**: Administración de proveedores y contratos
- ✅ **Reportes**: Dashboard y reportes analíticos
- ✅ **Agentes Inteligentes**: Automatización de tareas y alertas
- ✅ **Notificaciones**: Sistema de alertas en tiempo real

## 🏗️ Arquitectura

El sistema está construido con una arquitectura de microservicios:

- **Frontend**: Streamlit (Puerto 8501)
- **API Gateway**: FastAPI (Puerto 8000)
- **Microservicios**:
  - Equipos (Puerto 8001)
  - Proveedores (Puerto 8002)
  - Mantenimiento (Puerto 8003)
  - Reportes (Puerto 8004)
  - Agentes (Puerto 8005)
- **Base de Datos**: PostgreSQL 15 (Puerto 5432)

## 🚀 Inicio Rápido

### Prerequisitos

- Docker Desktop instalado
- Docker Compose instalado
- 8GB RAM mínimo
- Puertos 5432, 8000-8005, 8501 disponibles

### Instalación

1. **Clonar el repositorio**
```bash
git clone <tu-repositorio>
cd sistema-gestion-ti
```

2. **Configurar variables de entorno**
```bash
cp .env.example .env
# Editar .env con tus configuraciones
```

3. **Construir y levantar servicios**
```bash
docker-compose up --build -d
```

4. **Verificar que los servicios estén corriendo**
```bash
docker-compose ps
```

5. **Acceder a la aplicación**
- Frontend: http://localhost:8501
- API Gateway: http://localhost:8000
- Documentación API: http://localhost:8000/docs

## 🔧 Comandos Útiles

### Ver logs de todos los servicios
```bash
docker-compose logs -f
```

### Ver logs de un servicio específico
```bash
docker-compose logs -f frontend
docker-compose logs -f api-gateway
```

### Reiniciar un servicio
```bash
docker-compose restart frontend
```

### Detener todos los servicios
```bash
docker-compose down
```

### Detener y eliminar volúmenes (⚠️ borra los datos)
```bash
docker-compose down -v
```

### Reconstruir un servicio específico
```bash
docker-compose up -d --build frontend
```

### Acceder a la base de datos
```bash
docker exec -it ti-postgres psql -U postgres -d ti_management
```

## 📊 Verificación de Salud

### Verificar estado de todos los servicios
```bash
curl http://localhost:8000/health
```

### Verificar servicio individual
```bash
curl http://localhost:8001/health  # Equipos
curl http://localhost:8002/health  # Proveedores
curl http://localhost:8003/health  # Mantenimiento
curl http://localhost:8004/health  # Reportes
curl http://localhost:8005/health  # Agentes
```

## 🐛 Solución de Problemas

### Los servicios no inician
```bash
# Verificar logs
docker-compose logs

# Verificar que los puertos no estén en uso
netstat -an | grep 8501
netstat -an | grep 8000

# Limpiar y reconstruir
docker-compose down -v
docker-compose up --build -d
```

### Error de conexión a base de datos
```bash
# Verificar que PostgreSQL esté corriendo
docker-compose ps postgres

# Verificar logs de PostgreSQL
docker-compose logs postgres

# Reiniciar servicio de base de datos
docker-compose restart postgres
```

### Frontend no se conecta al API Gateway
1. Verificar que el API Gateway esté corriendo: `docker-compose ps api-gateway`
2. Revisar logs del frontend: `docker-compose logs frontend`
3. Verificar la variable `API_GATEWAY_URL` en `.env`

## 📁 Estructura del Proyecto

```
sistema-gestion-ti/
├── docker-compose.yml          # Orquestación de servicios
├── .env                        # Variables de entorno
├── database/
│   └── schema.sql             # Esquema de base de datos
├── frontend/                   # Aplicación Streamlit
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py
│   └── pages/
├── services/
│   ├── api_gateway/           # Gateway principal
│   ├── equipos_service/       # Gestión de equipos
│   ├── proveedores_service/   # Gestión de proveedores
│   ├── mantenimiento_service/ # Gestión de mantenimientos
│   ├── reportes_service/      # Reportes y análisis
│   └── agent_service/         # Agentes inteligentes
└── docs/                      # Documentación adicional
```

## 🔐 Seguridad

- Cambiar las credenciales por defecto en `.env`
- No compartir el archivo `.env`
- Usar HTTPS en producción
- Implementar autenticación en producción

## 📝 Desarrollo

### Agregar un nuevo endpoint
1. Modificar el archivo `main.py` del servicio correspondiente
2. Reconstruir el servicio: `docker-compose up -d --build <servicio>`

### Modificar el esquema de base de datos
1. Editar `database/schema.sql`
2. Eliminar el volumen de la base de datos: `docker-compose down -v`
3. Reconstruir: `docker-compose up -d`

## 🤝 Contribución

1. Fork el proyecto
2. Crea tu rama de feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto es de uso interno de la Universidad.

## 👥 Contacto

Departamento de TI - ti@universidad.edu

---

**Desarrollado con ❤️ para la gestión eficiente de recursos tecnológicos**