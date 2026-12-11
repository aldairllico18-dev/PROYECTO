-- ==========================================
-- 1. Tablas catálogo (sin llaves foráneas)
-- ==========================================
CREATE TABLE tipo_personal (
    id_tipo_personal SERIAL PRIMARY KEY,
    nombre_tipo VARCHAR(100) NOT NULL,
    descripcion TEXT
);

CREATE TABLE tipos_equipos (
    id_tipos_equipos SERIAL PRIMARY KEY,
    nombre_tipo VARCHAR(100) NOT NULL,
    descripcion TEXT
);

CREATE TABLE estado_equipos (
    id_estado_equipos SERIAL PRIMARY KEY,
    nombre_estado VARCHAR(50) NOT NULL,
    descripcion TEXT
);

CREATE TABLE estado_solicitud (
    id_estado_solicitud SERIAL PRIMARY KEY,
    nombre_estado VARCHAR(50) NOT NULL,
    descripcion TEXT
);

-- ==========================================
-- 2. Tablas principales
-- ==========================================
CREATE TABLE docente (
    id_docente SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    especialidad VARCHAR(100),
    dni VARCHAR(15) UNIQUE NOT NULL
);

CREATE TABLE personal_tecnico (
    id_personal_tecnico SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    id_tipo_personal INT NOT NULL REFERENCES tipo_personal(id_tipo_personal),
    dni VARCHAR(15) UNIQUE NOT NULL
);

CREATE TABLE equipos_informaticos (
    id_equipos SERIAL PRIMARY KEY,
    marca VARCHAR(100) NOT NULL,
    modelo VARCHAR(100) NOT NULL,
    id_tipo_equipos INT NOT NULL REFERENCES tipos_equipos(id_tipos_equipos),
    id_estado_equipos INT NOT NULL REFERENCES estado_equipos(id_estado_equipos)
);

-- ==========================================
-- 3. Tabla central de solicitudes
-- ==========================================
CREATE TABLE solicitud (
    id_solicitud SERIAL PRIMARY KEY,
    id_docente INT NOT NULL REFERENCES docente(id_docente),
    id_personal_tecnico INT NOT NULL REFERENCES personal_tecnico(id_personal_tecnico),
    id_equipos INT NOT NULL REFERENCES equipos_informaticos(id_equipos),
    fecha_solicitud TIMESTAMP DEFAULT NOW(),
    motivo TEXT,
    id_estado_solicitud INT NOT NULL REFERENCES estado_solicitud(id_estado_solicitud)
);

-- ==========================================
-- 4. Datos iniciales para los catálogos
-- ==========================================
INSERT INTO tipo_personal (nombre_tipo, descripcion) VALUES
('Personal Administrativo', 'Autoriza o rechaza solicitudes'),
('Practicante de Redes', 'Asigna y recibe equipos');

INSERT INTO tipos_equipos (nombre_tipo, descripcion) VALUES
('Laptop', 'Equipo portátil'),
('Proyector', 'Proyector multimedia');

INSERT INTO estado_equipos (nombre_estado, descripcion) VALUES
('Disponible', 'Listo para prestar'),
('Prestado', 'En uso por un docente'),
('Mantenimiento', 'En revisión técnica');

INSERT INTO estado_solicitud (nombre_estado, descripcion) VALUES
('Pendiente', 'Esperando autorización'),
('Aprobada', 'Solicitud autorizada'),
('Rechazada', 'Solicitud denegada');

-- ==========================================
-- 5. Desactivar RLS para acceso desde la app
-- ==========================================
ALTER TABLE tipo_personal DISABLE ROW LEVEL SECURITY;
ALTER TABLE tipos_equipos DISABLE ROW LEVEL SECURITY;
ALTER TABLE estado_equipos DISABLE ROW LEVEL SECURITY;
ALTER TABLE estado_solicitud DISABLE ROW LEVEL SECURITY;
ALTER TABLE docente DISABLE ROW LEVEL SECURITY;
ALTER TABLE personal_tecnico DISABLE ROW LEVEL SECURITY;
ALTER TABLE equipos_informaticos DISABLE ROW LEVEL SECURITY;
ALTER TABLE solicitud DISABLE ROW LEVEL SECURITY;