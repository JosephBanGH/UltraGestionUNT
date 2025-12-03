-- Esquema de Base de Datos para Sistema de Gestión TI
-- PostgreSQL 15

-- Eliminar tablas si existen (para desarrollo)
DROP TABLE IF EXISTS notificaciones CASCADE;
DROP TABLE IF EXISTS mantenimientos CASCADE;
DROP TABLE IF EXISTS contratos CASCADE;
DROP TABLE IF EXISTS equipos CASCADE;
DROP TABLE IF EXISTS proveedores CASCADE;
DROP TABLE IF EXISTS ubicaciones CASCADE;

-- Tabla de Ubicaciones
CREATE TABLE ubicaciones (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    edificio VARCHAR(50),
    piso VARCHAR(20),
    descripcion TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Proveedores
CREATE TABLE proveedores (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    ruc VARCHAR(20) UNIQUE,
    contacto VARCHAR(100),
    telefono VARCHAR(20),
    email VARCHAR(100),
    direccion TEXT,
    categoria VARCHAR(50),
    activo BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Equipos
CREATE TABLE equipos (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(50) NOT NULL UNIQUE,
    nombre VARCHAR(150) NOT NULL,
    tipo VARCHAR(50) NOT NULL,
    marca VARCHAR(100),
    modelo VARCHAR(100),
    numero_serie VARCHAR(100) UNIQUE,
    ubicacion_id INTEGER REFERENCES ubicaciones(id),
    estado VARCHAR(30) DEFAULT 'operativo',
    fecha_adquisicion DATE,
    costo_adquisicion DECIMAL(12, 2),
    proveedor_id INTEGER REFERENCES proveedores(id),
    garantia_meses INTEGER,
    fecha_vencimiento_garantia DATE,
    especificaciones JSONB,
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Contratos
CREATE TABLE contratos (
    id SERIAL PRIMARY KEY,
    proveedor_id INTEGER REFERENCES proveedores(id) ON DELETE CASCADE,
    numero_contrato VARCHAR(50) UNIQUE NOT NULL,
    tipo VARCHAR(50),
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    monto DECIMAL(12, 2),
    estado VARCHAR(30) DEFAULT 'activo',
    descripcion TEXT,
    documento_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Mantenimientos
CREATE TABLE mantenimientos (
    id SERIAL PRIMARY KEY,
    equipo_id INTEGER REFERENCES equipos(id) ON DELETE CASCADE,
    tipo VARCHAR(30) NOT NULL,
    fecha_programada DATE,
    fecha_realizada DATE,
    costo DECIMAL(10, 2),
    proveedor_id INTEGER REFERENCES proveedores(id),
    tecnico VARCHAR(100),
    estado VARCHAR(30) DEFAULT 'programado',
    descripcion TEXT,
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Notificaciones
CREATE TABLE notificaciones (
    id SERIAL PRIMARY KEY,
    tipo VARCHAR(50) NOT NULL,
    titulo VARCHAR(200) NOT NULL,
    mensaje TEXT NOT NULL,
    prioridad VARCHAR(20) DEFAULT 'normal',
    leida BOOLEAN DEFAULT false,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_leida TIMESTAMP,
    metadata JSONB
);

-- Índices para mejorar rendimiento
CREATE INDEX idx_equipos_codigo ON equipos(codigo);
CREATE INDEX idx_equipos_estado ON equipos(estado);
CREATE INDEX idx_equipos_ubicacion ON equipos(ubicacion_id);
CREATE INDEX idx_mantenimientos_equipo ON mantenimientos(equipo_id);
CREATE INDEX idx_mantenimientos_estado ON mantenimientos(estado);
CREATE INDEX idx_mantenimientos_fecha ON mantenimientos(fecha_programada);
CREATE INDEX idx_proveedores_activo ON proveedores(activo);
CREATE INDEX idx_contratos_proveedor ON contratos(proveedor_id);
CREATE INDEX idx_notificaciones_leida ON notificaciones(leida);

-- Función para actualizar updated_at automáticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers para actualizar updated_at
CREATE TRIGGER update_ubicaciones_updated_at BEFORE UPDATE ON ubicaciones
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_proveedores_updated_at BEFORE UPDATE ON proveedores
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_equipos_updated_at BEFORE UPDATE ON equipos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_contratos_updated_at BEFORE UPDATE ON contratos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_mantenimientos_updated_at BEFORE UPDATE ON mantenimientos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Datos de ejemplo para desarrollo
INSERT INTO ubicaciones (nombre, edificio, piso, descripcion) VALUES
    ('Lab Computación A', 'Edificio Central', '2do piso', 'Laboratorio principal de computación'),
    ('Lab Computación B', 'Edificio Central', '2do piso', 'Laboratorio secundario'),
    ('Oficina TI', 'Edificio Administrativo', '3er piso', 'Oficina del departamento de TI'),
    ('Sala Servidores', 'Edificio Central', 'Sótano', 'Centro de datos principal'),
    ('Biblioteca', 'Edificio Biblioteca', '1er piso', 'Área de computadoras de biblioteca');

INSERT INTO proveedores (nombre, ruc, contacto, telefono, email, categoria) VALUES
    ('Tech Solutions SAC', '20123456789', 'Juan Pérez', '987654321', 'ventas@techsol.com', 'Hardware'),
    ('Software Global', '20987654321', 'María García', '912345678', 'info@softglobal.com', 'Software'),
    ('Mantenimiento Pro', '20456789123', 'Carlos Ruiz', '998877665', 'contacto@mantpro.com', 'Servicios');

COMMIT;