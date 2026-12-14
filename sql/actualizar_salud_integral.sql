
USE salud_integral;

-- SERVICIOS DEL HOSPITAL
CREATE TABLE IF NOT EXISTS servicios (
    id_servicio INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion VARCHAR(255),
    precio DECIMAL(12,2) NOT NULL DEFAULT 0,
    estado ENUM('Activo','Inactivo') DEFAULT 'Activo'
);

-- ORDENES
CREATE TABLE IF NOT EXISTS ordenes (
    id_orden INT AUTO_INCREMENT PRIMARY KEY,
    id_paciente INT NOT NULL,
    id_medico INT NOT NULL,
    tipo_orden VARCHAR(100) NOT NULL,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    estado ENUM('Pendiente','En proceso','Finalizada','Cancelada')
        DEFAULT 'Pendiente',
    observacion TEXT,
    total DECIMAL(12,2) NOT NULL DEFAULT 0
);

-- DETALLE DE ORDEN
CREATE TABLE IF NOT EXISTS detalle_orden (
    id_detalle_orden INT AUTO_INCREMENT PRIMARY KEY,
    id_orden INT NOT NULL,
    id_servicio INT NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(12,2) NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL,
    observacion TEXT,
    FOREIGN KEY (id_orden) REFERENCES ordenes(id_orden)
        ON DELETE CASCADE,
    FOREIGN KEY (id_servicio) REFERENCES servicios(id_servicio)
);

-- USUARIOS Y ROLES
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    usuario VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    salt VARCHAR(255) NOT NULL,
    rol ENUM('Administrador','Empleado') DEFAULT 'Empleado',
    estado ENUM('Activo','Inactivo') DEFAULT 'Activo'
);

-- SERVICIOS DE PRUEBA
INSERT INTO servicios (nombre, descripcion, precio)
SELECT 'Consulta general', 'Consulta médica general', 50000
WHERE NOT EXISTS (
    SELECT 1 FROM servicios WHERE nombre = 'Consulta general'
);

INSERT INTO servicios (nombre, descripcion, precio)
SELECT 'Examen de laboratorio', 'Examen clínico', 35000
WHERE NOT EXISTS (
    SELECT 1 FROM servicios WHERE nombre = 'Examen de laboratorio'
);

INSERT INTO servicios (nombre, descripcion, precio)
SELECT 'Curación', 'Servicio de curación', 25000
WHERE NOT EXISTS (
    SELECT 1 FROM servicios WHERE nombre = 'Curación'
);
