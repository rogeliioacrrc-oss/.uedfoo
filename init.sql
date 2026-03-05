
CREATE TABLE usuarios (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    tipo_usuario ENUM('administrador', 'profesor', 'representante', 'estudiante') NOT NULL,
    activo TINYINT(1) DEFAULT 1,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE administradores (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    usuario_id INT(11) NOT NULL UNIQUE,
    cedula VARCHAR(10) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    cargo VARCHAR(100) DEFAULT 'Administrativo',
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    CONSTRAINT chk_admin_cedula CHECK (cedula REGEXP '^[0-9]+$') 
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE profesores (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    usuario_id INT(11) NOT NULL UNIQUE,
    cedula VARCHAR(10) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    telefono VARCHAR(20),
    codigo_profesor VARCHAR(50) UNIQUE,
    especialidad VARCHAR(100),
    fecha_contratacion DATE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    CONSTRAINT chk_prof_cedula CHECK (cedula REGEXP '^[0-9]+$') 
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE representantes (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    usuario_id INT(11) NOT NULL UNIQUE,
    cedula VARCHAR(10) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    telefono VARCHAR(20),
    direccion VARCHAR(255),
    parentesco VARCHAR(50),
    ocupacion VARCHAR(100),
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    CONSTRAINT chk_rep_cedula CHECK (cedula REGEXP '^[0-9]+$') 
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE estudiantes (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    usuario_id INT(11) NOT NULL UNIQUE,
    representante_id INT(11), 
    cedula VARCHAR(10) UNIQUE, 
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    codigo_estudiante VARCHAR(50) UNIQUE,
    fecha_nacimiento DATE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (representante_id) REFERENCES representantes(id) ON DELETE SET NULL,
    CONSTRAINT chk_est_cedula CHECK (cedula REGEXP '^[0-9]+$') 
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE cursos (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    grado VARCHAR(20) NOT NULL,  
    anio_lectivo VARCHAR(10),    
    profesor_titular_id INT(11),  
    FOREIGN KEY (profesor_titular_id) REFERENCES profesores(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE asignaturas (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    codigo VARCHAR(20) UNIQUE,
    nombre VARCHAR(100) NOT NULL, 
    tipo VARCHAR(50),
    curso_id INT(11),    
    profesor_id INT(11), 
    FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE CASCADE,
    FOREIGN KEY (profesor_id) REFERENCES profesores(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE estudiantes_curso (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    estudiante_id INT(11) NOT NULL,
    curso_id INT(11) NOT NULL,
    anio_lectivo VARCHAR(10),
    activo TINYINT(1) DEFAULT 1,
    FOREIGN KEY (estudiante_id) REFERENCES estudiantes(id) ON DELETE CASCADE,
    FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE CASCADE,
    UNIQUE KEY `idx_estudiante_anio` (`estudiante_id`,`anio_lectivo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE notificaciones (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    tipo_notificacion ENUM('reunion', 'evento', 'tutoria', 'general', 'tarea') NOT NULL DEFAULT 'general',
    titulo VARCHAR(255) NOT NULL,
    descripcion TEXT,
    fecha_hora DATETIME,
    lugar VARCHAR(255),
    creada_por INT(11),   
    curso_id INT(11),      
    asignatura_id INT(11),   
    estado ENUM('programada', 'cancelada', 'completada') DEFAULT 'programada',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (creada_por) REFERENCES usuarios(id) ON DELETE SET NULL,
    FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE CASCADE,
    FOREIGN KEY (asignatura_id) REFERENCES asignaturas(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE destinatarios_notificacion (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    notificacion_id INT(11) NOT NULL,
    usuario_id INT(11) NOT NULL, 
    leida TINYINT(1) DEFAULT 0,
    fecha_leida DATETIME,
    FOREIGN KEY (notificacion_id) REFERENCES notificaciones(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    UNIQUE KEY `idx_notif_usuario` (`notificacion_id`,`usuario_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE respuestas_notificacion (
    id INT(11) PRIMARY KEY AUTO_INCREMENT,
    notificacion_id INT(11) NOT NULL,
    usuario_id INT(11) NOT NULL, 
    estado_respuesta ENUM('pendiente', 'asistira', 'no_asistira') NOT NULL DEFAULT 'pendiente',
    observacion TEXT NULL,
    fecha_respuesta DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (notificacion_id) REFERENCES notificaciones(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    UNIQUE KEY `idx_notif_usuario_respuesta` (notificacion_id, usuario_id) 
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

DESCRIBE profesores;
ALTER TABLE profesores
ADD genero ENUM('Masculino','Femenino','Otro') NOT NULL DEFAULT 'Otro' AFTER apellido,
ADD fecha_nacimiento DATE AFTER genero,
ADD titulo_profesional VARCHAR(150) AFTER telefono,
ADD nivel_formacion VARCHAR(100) AFTER titulo_profesional,
ADD especialidad VARCHAR(100) AFTER nivel_formacion,
ADD experiencia_laboral INT COMMENT 'Años de experiencia' AFTER especialidad,
ADD tipo_contrato ENUM('Nombramiento','Contrato') NOT NULL DEFAULT 'Contrato' AFTER experiencia_laboral;

ALTER TABLE representantes
ADD estado_civil ENUM('Soltero','Casado','Divorciado','Viudo','Union Libre') AFTER parentesco,
ADD nivel_instruccion VARCHAR(100) AFTER ocupacion,
ADD correo_electronico VARCHAR(150) AFTER telefono;

SELECT id, usuario_id, nombre, apellido FROM profesores;

SELECT * FROM cursos;

SELECT * FROM estudiantes_curso WHERE activo = 1;

UPDATE estudiantes_curso SET activo = 1;


ALTER TABLE estudiantes_curso MODIFY activo TINYINT(1) DEFAULT 1;
DESCRIBE asignaturas;

INSERT INTO estudiantes_curso (estudiante_id, curso_id, anio_lectivo, activo) VALUES 
(ID_RAUL, 1, '2024-2025', 1),
(ID_ALEJANDRO, 1, '2024-2025', 1);
UPDATE estudiantes_curso SET activo = 1 WHERE estudiante_id IN (8, 9);
DESCRIBE usuarios;
ALTER TABLE notificaciones ADD COLUMN tipo VARCHAR(50) DEFAULT 'General';
SELECT * 
FROM respuestas_notificacion 
WHERE notificacion_id = 23;

SELECT * FROM respuestas_notificacion;

SELECT * 
FROM respuestas_notificacion
WHERE notificacion_id = 23;

SELECT * 
FROM respuestas_notificacion
WHERE notificacion_id = 21;
DESCRIBE usuarios;
