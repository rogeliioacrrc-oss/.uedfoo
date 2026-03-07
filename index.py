from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask import Flask, render_template, request, session, redirect, url_for, flash, jsonify
from datetime import date, datetime
from conex_bd import ejecutar_consulta, ejecutar_modificacion 
import conex_bd
import datetime 
app = Flask(__name__)
app.secret_key = 'super_clave_secreta_y_larga_para_seguridad' 
def validar_cedula_ecuador(cedula):
    if not cedula or len(cedula) != 10 or not cedula.isdigit():
        return False
    return True
def requiere_rol(roles_permitidos):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'id_usuario' not in session:
                flash('Debes iniciar sesión para acceder.', 'danger')
                return redirect(url_for('login'))
                
            current_rol = session.get('rol', '').lower()
            roles_a_evaluar = roles_permitidos
            if isinstance(roles_a_evaluar, str):
                roles_a_evaluar = [roles_a_evaluar]
                
            if current_rol not in [r.lower() for r in roles_a_evaluar]:
                flash(f'Acceso denegado. Se requiere ser: {", ".join(roles_a_evaluar)}', 'danger')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def home():
    if 'rol' in session:
        return redirect(url_for('dashboard_router'))
    return render_template('index.html')

@app.route('/index.html') 
def index_redirect(): return render_template('index.html')

@app.route('/academica-inicial.html')
def academica_inicial(): return render_template('academica-inicial.html')

@app.route('/academica-basica-elemental.html')
def academica_elemental(): return render_template('academica-basica-elemental.html')

@app.route('/academica-basica-media.html')
def academica_media(): return render_template('academica-basica-media.html')

@app.route('/historia.html')
def historia(): return render_template('historia.html')

@app.route('/nosotros.html')
def nosotros(): return render_template('nosotros.html')

@app.route('/totales.html')
def totales(): return render_template('totales.html')

@app.route('/docentes.html')
def docentes_publico(): return render_template('docentes.html')

@app.route('/eventos.html')
def eventos(): return render_template('eventos.html')

@app.route('/galeria.html')
def galeria(): return render_template('galeria.html')

@app.route('/contacto.html')
def contacto(): return render_template('contacto.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        cedula_ingresada = request.form['username'].strip() 
        password_ingresada = request.form['password'].strip()
        query = """
            SELECT u.id, u.password_hash, u.tipo_usuario, u.activo,
                   COALESCE(a.nombre, p.nombre, r.nombre, e.nombre) as nombre,
                   COALESCE(a.apellido, p.apellido, r.apellido, e.apellido) as apellido
            FROM usuarios u
            LEFT JOIN administradores a ON u.id = a.usuario_id
            LEFT JOIN profesores p ON u.id = p.usuario_id
            LEFT JOIN representantes r ON u.id = r.usuario_id
            LEFT JOIN estudiantes e ON u.id = e.usuario_id
            WHERE 
                (a.cedula = %s OR p.cedula = %s OR r.cedula = %s OR e.cedula = %s)
                AND u.activo = 1
        """
        usuario = ejecutar_consulta(query, (cedula_ingresada, cedula_ingresada, cedula_ingresada, cedula_ingresada), fetch_one=True)
        if usuario and check_password_hash(usuario['password_hash'], password_ingresada):
            session['id_usuario'] = usuario['id']
            session['rol'] = usuario['tipo_usuario']
            session['nombre'] = f"{usuario['nombre']} {usuario['apellido']}"
            flash(f'¡Bienvenido, {session["nombre"]}!', 'success')
            return redirect(url_for('dashboard_router'))
        else:
            flash('Cédula o contraseña incorrectos.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard/router')
def dashboard_router():
    rol = session.get('rol', '').lower()
    if rol == 'administrador': return redirect(url_for('admin_dashboard'))
    elif rol == 'profesor': return redirect(url_for('panel_profesor'))
    elif rol == 'estudiante': return redirect(url_for('panel_estudiante'))
    elif rol == 'representante': return redirect(url_for('panel_representante'))
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
@requiere_rol('administrador')
def admin_dashboard(): 
    return render_template('admin_dashboard.html')

@app.route('/admin/cursos')
@requiere_rol('administrador')
def admin_cursos():
    query = """
        SELECT c.id, c.grado, c.anio_lectivo,
               COALESCE(CONCAT(p.nombre, ' ', p.apellido), 'Sin Asignar') as profesor_titular
        FROM cursos c
        LEFT JOIN profesores p ON c.profesor_titular_id = p.id
        ORDER BY FIELD(LOWER(c.grado), 
            'primero', 'segundo', 'tercero', 'cuarto', 
            'quinto', 'sexto', 'septimo', 'octavo', 
            'noveno', 'decimo'
        ) ASC, c.anio_lectivo DESC
    """
    cursos = ejecutar_consulta(query)
    profesores = ejecutar_consulta("""
        SELECT id, CONCAT(apellido, ', ', nombre) as nombre_completo 
        FROM profesores 
        ORDER BY apellido
    """)
    return render_template('admin_cursos.html', cursos=cursos, profesores=profesores)

@app.route('/admin/cursos/crear', methods=['POST'])
@requiere_rol('administrador')
def crear_curso():
    grado = request.form.get('grado')
    anio = request.form.get('anio_lectivo')
    id_tutor = request.form.get('profesor_titular_id')
    try:
        existe = ejecutar_consulta("SELECT id FROM cursos WHERE grado=%s AND anio_lectivo=%s", (grado, anio), fetch_one=True)
        if existe:
            flash('Este curso ya existe para el año lectivo seleccionado.', 'warning')
            return redirect(url_for('admin_cursos'))
        ejecutar_modificacion(
            "INSERT INTO cursos (grado, anio_lectivo, profesor_titular_id) VALUES (%s, %s, %s)",
            (grado, anio, id_tutor if id_tutor and id_tutor != "" else None)
        )
        flash(f'Curso {grado} creado exitosamente.', 'success')
    except Exception as e:
        flash(f'Error al crear curso: {e}', 'danger')
    return redirect(url_for('admin_cursos'))

@app.route('/admin/cursos/editar/<int:id_curso>', methods=['GET', 'POST'])
@requiere_rol('administrador')
def editar_curso(id_curso):
    if request.method == 'POST':
        grado = request.form.get('grado')
        anio = request.form.get('anio_lectivo')
        id_tutor = request.form.get('profesor_titular_id')
        ejecutar_modificacion(
            "UPDATE cursos SET grado=%s, anio_lectivo=%s, profesor_titular_id=%s WHERE id=%s",
            (grado, anio, id_tutor if id_tutor and id_tutor != "" else None, id_curso)
        )
        flash('Curso actualizado correctamente.', 'success')
        return redirect(url_for('admin_cursos'))
    curso = ejecutar_consulta("SELECT * FROM cursos WHERE id = %s", (id_curso,), fetch_one=True)
    profesores = ejecutar_consulta("SELECT id, CONCAT(apellido, ', ', nombre) as nombre_completo FROM profesores ORDER BY apellido")
    return render_template('admin_editar_curso.html', curso=curso, profesores=profesores)

@app.route('/admin/cursos/eliminar/<int:id_curso>', methods=['POST'])
@requiere_rol('administrador')
def eliminar_curso(id_curso):
    ejecutar_modificacion("DELETE FROM cursos WHERE id = %s", (id_curso,))
    flash('Curso eliminado.', 'success')
    return redirect(url_for('admin_cursos'))

@app.route('/admin/curso/gestionar/<int:id_curso>')
@requiere_rol('administrador')
def gestionar_curso(id_curso):
    curso = ejecutar_consulta("SELECT * FROM cursos WHERE id = %s", (id_curso,), fetch_one=True)
    if not curso: return redirect(url_for('admin_cursos'))
    est_en_curso = ejecutar_consulta("""
        SELECT e.id, e.cedula, e.nombre, e.apellido
        FROM estudiantes e
        JOIN estudiantes_curso ec ON e.id = ec.estudiante_id
        WHERE ec.curso_id = %s AND ec.activo = 1
        ORDER BY e.apellido
    """, (id_curso,))
    est_disponibles = ejecutar_consulta("""
        SELECT e.id, e.cedula, e.nombre, e.apellido
        FROM estudiantes e 
        WHERE e.id NOT IN (SELECT estudiante_id FROM estudiantes_curso WHERE activo = 1)
        ORDER BY e.apellido
    """)
    return render_template('admin_gestionar_curso.html', curso=curso, estudiantes_en_curso=est_en_curso, estudiantes_disponibles=est_disponibles)

@app.route('/admin/curso/asignar_estudiante/<int:id_curso>', methods=['POST'])
@requiere_rol('administrador')
def asignar_estudiante_curso(id_curso):
    id_est = request.form.get('id_estudiante')
    curso = ejecutar_consulta("SELECT anio_lectivo FROM cursos WHERE id=%s", (id_curso,), fetch_one=True)
    ejecutar_modificacion("UPDATE estudiantes_curso SET activo=0 WHERE estudiante_id=%s AND activo=1", (id_est,))
    ejecutar_modificacion("INSERT INTO estudiantes_curso (estudiante_id, curso_id, anio_lectivo, activo) VALUES (%s, %s, %s, 1)", (id_est, id_curso, curso['anio_lectivo']))
    flash('Estudiante inscrito.', 'success')
    return redirect(url_for('gestionar_curso', id_curso=id_curso))

@app.route('/admin/curso/remover_estudiante/<int:id_curso>/<int:id_estudiante>', methods=['POST'])
@requiere_rol('administrador')
def remover_estudiante_curso(id_curso, id_estudiante):
    ejecutar_modificacion("UPDATE estudiantes_curso SET activo=0 WHERE estudiante_id=%s AND curso_id=%s", (id_estudiante, id_curso))
    flash('Estudiante removido.', 'success')
    return redirect(url_for('gestionar_curso', id_curso=id_curso))

@app.route('/admin/profesores')
@requiere_rol('administrador')
def admin_profesores():
    query = """
        SELECT 
            p.id,
            p.cedula,
            p.nombre,
            p.apellido,
            p.genero,
            p.fecha_nacimiento,
            u.email,
            p.telefono,
            p.direccion,
            p.titulo_profesional,
            p.nivel_formacion,
            p.especialidad,
            p.experiencia_laboral,
            p.tipo_contrato,
            p.fecha_contratacion
        FROM profesores p
        JOIN usuarios u ON p.usuario_id = u.id
        ORDER BY p.apellido ASC
    """
    profesores = ejecutar_consulta(query)
    return render_template('admin_profesores.html', profesores=profesores)

@app.route('/admin/profesores/crear', methods=['POST'])
@requiere_rol('administrador')
def crear_profesor():
    cedula = request.form['cedula']
    if not validar_cedula_ecuador(cedula):
        flash('Cédula inválida.', 'danger')
        return redirect(url_for('admin_profesores'))
    password = request.form['password']
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    genero = request.form['genero']
    fecha_nacimiento = request.form.get('fecha_nacimiento') or None
    email = request.form['email']
    telefono = request.form.get('telefono') or ""
    direccion = request.form.get('direccion') or ""
    titulo_profesional = request.form.get('titulo_profesional') or ""
    nivel_formacion = request.form.get('nivel_formacion') or ""
    especialidad = request.form.get('especialidad') or ""
    experiencia_laboral = request.form.get('experiencia_laboral') or 0
    tipo_contrato = request.form.get('tipo_contrato')
    fecha_contratacion = request.form.get('fecha_contratacion') or date.today().strftime('%Y-%m-%d')
    hash_pwd = generate_password_hash(password)
    existe = ejecutar_consulta(
        "SELECT usuario_id FROM profesores WHERE cedula = %s",
        (cedula,)
    )
    if existe:
        flash('El profesor ya existe. Use el botón de editar.', 'warning')
        return redirect(url_for('admin_profesores'))
    conn = conex_bd.conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (email, password_hash, tipo_usuario) VALUES (%s, %s, 'profesor')",
            (email, hash_pwd)
        )
        usuario_id = cursor.lastrowid
        cursor.execute("""
            INSERT INTO profesores (
                usuario_id, cedula, nombre, apellido, genero, fecha_nacimiento,
                telefono, direccion, titulo_profesional, nivel_formacion,
                especialidad, experiencia_laboral, tipo_contrato, fecha_contratacion
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            usuario_id, cedula, nombre, apellido, genero, fecha_nacimiento,
            telefono, direccion, titulo_profesional, nivel_formacion,
            especialidad, experiencia_laboral, tipo_contrato, fecha_contratacion
        ))
        conn.commit()
        flash('Profesor creado exitosamente.', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error al crear profesor: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('admin_profesores'))

@app.route('/admin/profesor/editar/<int:id_profesor>', methods=['GET', 'POST'])
@requiere_rol('administrador')
def editar_profesor(id_profesor):
    prof = ejecutar_consulta(
        "SELECT usuario_id FROM profesores WHERE id=%s",
        (id_profesor,),
        fetch_one=True
    )
    if not prof:
        return redirect(url_for('admin_profesores'))
    if request.method == 'POST':
        try:
            ejecutar_modificacion(
                "UPDATE usuarios SET email=%s WHERE id=%s",
                (request.form['email'], prof['usuario_id'])
            )
            ejecutar_modificacion("""
                UPDATE profesores SET
                    cedula=%s,
                    nombre=%s,
                    apellido=%s,
                    genero=%s,
                    fecha_nacimiento=%s,
                    telefono=%s,
                    direccion=%s,
                    titulo_profesional=%s,
                    nivel_formacion=%s,
                    especialidad=%s,
                    experiencia_laboral=%s,
                    tipo_contrato=%s,
                    fecha_contratacion=%s
                WHERE id=%s
            """, (
                request.form['cedula'],
                request.form['nombre'],
                request.form['apellido'],
                request.form['genero'],
                request.form.get('fecha_nacimiento'),
                request.form['telefono'],
                request.form['direccion'],
                request.form['titulo_profesional'],
                request.form['nivel_formacion'],
                request.form['especialidad'],
                request.form['experiencia_laboral'],
                request.form['tipo_contrato'],
                request.form.get('fecha_contratacion'),
                id_profesor
            ))
            flash('Profesor actualizado correctamente.', 'success')
        except Exception as e:
            flash(f'Error al actualizar: {e}', 'danger')
        return redirect(url_for('admin_profesores'))
    profesor = ejecutar_consulta("""
        SELECT p.*, u.email
        FROM profesores p
        JOIN usuarios u ON p.usuario_id = u.id
        WHERE p.id=%s
    """, (id_profesor,), fetch_one=True)

    return render_template('admin_editar_profesor.html', profesor=profesor)

@app.route('/admin/profesores/eliminar/<int:id_profesor>', methods=['POST'])
@requiere_rol('administrador')
def eliminar_profesor(id_profesor):
    try:
        ejecutar_modificacion("DELETE FROM profesores WHERE id=%s", (id_profesor,))
        flash('Profesor eliminado correctamente.', 'success')
    except Exception as e:
        flash(f'Error al eliminar: {e}', 'danger')
    return redirect(url_for('admin_profesores'))

@app.route('/admin/estudiantes')
@requiere_rol('administrador')
def admin_estudiantes():
    query = """
        SELECT e.id, e.cedula, e.nombre, e.apellido, e.direccion,
               COALESCE(c.grado, 'Sin Curso Asignado') as grado_curso, 
               CONCAT(r.nombre, ' ', r.apellido) as nombre_representante
        FROM estudiantes e 
        JOIN usuarios u ON e.usuario_id = u.id
        LEFT JOIN estudiantes_curso ec ON e.id = ec.estudiante_id AND ec.activo = 1 
        LEFT JOIN cursos c ON ec.curso_id = c.id
        LEFT JOIN representantes r ON e.representante_id = r.id
        ORDER BY FIELD(LOWER(c.grado), 
            'primero', 'segundo', 'tercero', 'cuarto', 
            'quinto', 'sexto', 'septimo', 'octavo', 'noveno', 'decimo'
        ) ASC, e.apellido ASC
    """
    estudiantes_crudos = ejecutar_consulta(query)
    estudiantes_agrupados = {}
    for est in estudiantes_crudos:
        grado = est['grado_curso']
        if grado not in estudiantes_agrupados:
            estudiantes_agrupados[grado] = []
        estudiantes_agrupados[grado].append(est)
    cursos = ejecutar_consulta("SELECT id, grado, anio_lectivo FROM cursos ORDER BY grado")
    representantes = ejecutar_consulta("SELECT id, cedula, nombre, apellido FROM representantes ORDER BY apellido")
    return render_template('admin_estudiantes.html', 
                           estudiantes_agrupados=estudiantes_agrupados, 
                           cursos=cursos, 
                           representantes=representantes)

@app.route('/admin/estudiantes/crear', methods=['POST'])
@requiere_rol('administrador')
def crear_estudiante():
    import conex_bd
    conn = conex_bd.conectar()
    cursor = conn.cursor(dictionary=True)
    try:
        cedula = request.form.get('cedula')
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        email = request.form.get('email')
        password = request.form.get('password')
        direccion = request.form.get('direccion')
        fecha_nac = request.form.get('fecha_nacimiento')
        id_rep = request.form.get('id_representante')
        curso_id = request.form.get('curso_id')
        hash_pwd = generate_password_hash(password)
        cursor.execute("INSERT INTO usuarios (email, password_hash, tipo_usuario) VALUES (%s, %s, 'estudiante')", (email, hash_pwd))
        id_user = cursor.lastrowid 
        cursor.execute("""INSERT INTO estudiantes (usuario_id, representante_id, cedula, nombre, apellido, direccion, fecha_nacimiento) 
                          VALUES (%s, %s, %s, %s, %s, %s, %s)""", 
                       (id_user, id_rep, cedula, nombre, apellido, direccion, fecha_nac))
        id_est_nuevo = cursor.lastrowid
        if curso_id and curso_id != "":
            cursor.execute("SELECT anio_lectivo FROM cursos WHERE id=%s", (curso_id,))
            res = cursor.fetchone()
            anio = res['anio_lectivo'] if res else "2024-2025"
            cursor.execute("INSERT INTO estudiantes_curso (estudiante_id, curso_id, anio_lectivo, activo) VALUES (%s, %s, %s, 1)", 
                           (id_est_nuevo, curso_id, anio))
        conn.commit()
        flash('Estudiante creado con éxito', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error: {e}', 'danger')
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for('admin_estudiantes'))

@app.route('/admin/estudiante/editar/<int:id_estudiante>', methods=['GET', 'POST'])
@requiere_rol('administrador')
def editar_estudiante(id_estudiante):
    est_info = ejecutar_consulta("SELECT usuario_id FROM estudiantes WHERE id=%s", (id_estudiante,), fetch_one=True)
    if request.method == 'POST':
        curso_id = request.form.get('curso_id')
        try:
            ejecutar_modificacion("UPDATE usuarios SET email=%s WHERE id=%s", (request.form['email'], est_info['usuario_id']))
            ejecutar_modificacion("""UPDATE estudiantes SET cedula=%s, nombre=%s, apellido=%s, direccion=%s, 
                                     fecha_nacimiento=%s, representante_id=%s WHERE id=%s""", 
                                  (request.form['cedula'], request.form['nombre'], request.form['apellido'], 
                                   request.form['direccion'], request.form['fecha_nacimiento'], request.form['id_representante'], id_estudiante))
            ejecutar_modificacion("UPDATE estudiantes_curso SET activo=0 WHERE estudiante_id=%s", (id_estudiante,))
            if curso_id and curso_id != "":
                info_c = ejecutar_consulta("SELECT anio_lectivo FROM cursos WHERE id=%s", (curso_id,), fetch_one=True)
                ejecutar_modificacion("""INSERT INTO estudiantes_curso (estudiante_id, curso_id, anio_lectivo, activo) 
                                         VALUES (%s, %s, %s, 1) ON DUPLICATE KEY UPDATE curso_id=%s, activo=1""", 
                                      (id_estudiante, curso_id, info_c['anio_lectivo'], curso_id))
            flash('Actualizado correctamente', 'success')
        except Exception as e:
            flash(f'Error: {e}', 'danger')
        return redirect(url_for('admin_estudiantes'))
    estudiante = ejecutar_consulta("""
    SELECT e.*, u.email, ec.curso_id, 
           r.nombre AS nombre_rep, r.apellido AS apellido_rep, r.cedula AS cedula_rep
    FROM estudiantes e 
    JOIN usuarios u ON e.usuario_id = u.id 
    LEFT JOIN representantes r ON e.representante_id = r.id
    LEFT JOIN estudiantes_curso ec ON e.id = ec.estudiante_id AND ec.activo = 1 
    WHERE e.id = %s
""", (id_estudiante,), fetch_one=True)
    representantes = ejecutar_consulta("SELECT id, cedula, nombre, apellido FROM representantes ORDER BY apellido")
    cursos = ejecutar_consulta("SELECT id, grado FROM cursos ORDER BY grado")
    return render_template('admin_editar_estudiante.html', estudiante=estudiante, representantes=representantes, cursos=cursos)

@app.route('/admin/estudiantes/eliminar/<int:id_estudiante>', methods=['POST'])
@requiere_rol('administrador')
def eliminar_estudiante(id_estudiante):
    user_id = ejecutar_consulta("SELECT usuario_id FROM estudiantes WHERE id=%s", (id_estudiante,), fetch_one=True)
    if user_id:
        ejecutar_modificacion("DELETE FROM estudiantes_curso WHERE estudiante_id=%s", (id_estudiante,))
        ejecutar_modificacion("DELETE FROM usuarios WHERE id=%s", (user_id['usuario_id'],))
        flash('Estudiante eliminado', 'warning')
    return redirect(url_for('admin_estudiantes'))

@app.route('/admin/representantes')
@requiere_rol('administrador')
def admin_representantes():
    query = "SELECT r.id, r.cedula, r.nombre, r.apellido, u.email, r.telefono, r.parentesco FROM representantes r JOIN usuarios u ON r.usuario_id = u.id ORDER BY r.apellido ASC"
    return render_template('admin_representantes.html', representantes=ejecutar_consulta(query))
@app.route('/admin/representantes/crear', methods=['POST'])
@requiere_rol('administrador')
def crear_representante():
    cedula = request.form['cedula']
    password = request.form['password']
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    telefono = request.form.get('telefono')
    direccion = request.form.get('direccion')
    parentesco = request.form.get('parentesco')
    estado_civil = request.form.get('estado_civil')
    ocupacion = request.form.get('ocupacion')
    nivel_instruccion = request.form.get('nivel_instruccion')
    hash_pwd = generate_password_hash(password)
    try:
        id_user = ejecutar_modificacion(
            "INSERT INTO usuarios (email, password_hash, tipo_usuario) VALUES (%s, %s, 'representante')", 
            (email, hash_pwd), get_last_id=True
        )
        if id_user:
            try:
                query_rep = """
                    INSERT INTO representantes 
                    (usuario_id, cedula, nombre, apellido, telefono, direccion, 
                     parentesco, estado_civil, ocupacion, nivel_instruccion, correo_electronico) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                ejecutar_modificacion(query_rep, (
                    id_user, cedula, nombre, apellido, telefono, direccion,
                    parentesco, estado_civil, ocupacion, nivel_instruccion, email
                ))
                flash('Representante creado exitosamente.', 'success')
            except Exception as e:
                ejecutar_modificacion("DELETE FROM usuarios WHERE id=%s", (id_user,))
                flash(f'Error en datos del representante: {e}', 'danger')
        else:
            flash('Error: El correo ya existe.', 'danger')
    except Exception as e:
        flash(f'Error General: {e}', 'danger')
    return redirect(url_for('admin_representantes'))

@app.route('/admin/representante/editar/<int:id_representante>', methods=['GET', 'POST'])
@requiere_rol('administrador')
def editar_representante(id_representante):
    rep_info = ejecutar_consulta("SELECT usuario_id FROM representantes WHERE id=%s", (id_representante,), fetch_one=True)
    if not rep_info:
        flash('Representante no encontrado.', 'danger')
        return redirect(url_for('admin_representantes'))
    if request.method == 'POST':
        email_nuevo = request.form.get('email')
        cedula = request.form.get('cedula')
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        telefono = request.form.get('telefono')
        direccion = request.form.get('direccion')
        parentesco = request.form.get('parentesco')
        estado_civil = request.form.get('estado_civil')
        ocupacion = request.form.get('ocupacion')
        nivel_instruccion = request.form.get('nivel_instruccion')
        print(f"--- ACTUALIZANDO REPRESENTANTE ID: {id_representante} ---")
        print(f"Email: {email_nuevo} | Estado Civil: {estado_civil} | Nombre: {nombre}")
        try:
            sql_usuario = "UPDATE usuarios SET email=%s WHERE id=%s"
            ejecutar_modificacion(sql_usuario, (email_nuevo, rep_info['usuario_id']))
            sql_representante = """
                UPDATE representantes 
                SET cedula=%s, 
                    nombre=%s, 
                    apellido=%s, 
                    telefono=%s, 
                    direccion=%s, 
                    parentesco=%s, 
                    ocupacion=%s, 
                    estado_civil=%s, 
                    nivel_instruccion=%s, 
                    correo_electronico=%s
                WHERE id=%s
            """
            valores_rep = (
                cedula, nombre, apellido, telefono, direccion, 
                parentesco, ocupacion, estado_civil, nivel_instruccion, 
                email_nuevo, id_representante
            )
            ejecutar_modificacion(sql_representante, valores_rep)
            flash('Representante y credenciales actualizados correctamente.', 'success')
            return redirect(url_for('admin_representantes'))
        except Exception as e:
            print(f"ERROR CRÍTICO AL ACTUALIZAR: {e}")
            flash(f'Error al guardar en la base de datos: {e}', 'danger')
    representante = ejecutar_consulta("""
        SELECT r.*, u.email 
        FROM representantes r 
        JOIN usuarios u ON r.usuario_id = u.id 
        WHERE r.id=%s
    """, (id_representante,), fetch_one=True)
    if not representante:
        flash('No se pudo cargar la información del representante.', 'danger')
        return redirect(url_for('admin_representantes'))
    return render_template('admin_editar_representante.html', 
                           representante=representante, 
                           id_representante=id_representante)
    
@app.route('/admin/representantes/eliminar/<int:id_representante>', methods=['POST'])
@requiere_rol('administrador')
def eliminar_representante(id_representante):
    data = ejecutar_consulta("SELECT usuario_id FROM representantes WHERE id=%s", (id_representante,), fetch_one=True)
    if data: ejecutar_modificacion("DELETE FROM usuarios WHERE id=%s", (data['usuario_id'],)); flash('Eliminado.', 'success')
    return redirect(url_for('admin_representantes'))

@app.route('/admin/asignaturas')
@requiere_rol('administrador')
def admin_asignaturas():
    query = """
        SELECT a.id, a.nombre, a.tipo,
               c.grado as curso_grado, c.anio_lectivo,
               COALESCE(CONCAT(p.nombre, ' ', p.apellido), 'Sin Docente') as profesor_nombre 
        FROM asignaturas a 
        LEFT JOIN cursos c ON a.curso_id = c.id 
        LEFT JOIN profesores p ON a.profesor_id = p.id 
        ORDER BY FIELD(LOWER(c.grado), 
            'primero', 'segundo', 'tercero', 'cuarto', 
            'quinto', 'sexto', 'septimo', 'octavo', 'noveno', 'decimo'
        ) ASC, a.nombre ASC
    """
    asignaturas_lista = ejecutar_consulta(query)
    asignaturas_agrupadas = {}
    for asig in asignaturas_lista:
        grado = asig['curso_grado'] if asig['curso_grado'] else 'Sin Curso Asignado'
        if grado not in asignaturas_agrupadas:
            asignaturas_agrupadas[grado] = []
        asignaturas_agrupadas[grado].append(asig)
    cursos = ejecutar_consulta("SELECT id, grado, anio_lectivo FROM cursos ORDER BY grado")
    profesores = ejecutar_consulta("SELECT id, nombre, apellido FROM profesores ORDER BY apellido")
    return render_template('admin_asignaturas.html', 
                           asignaturas_agrupadas=asignaturas_agrupadas, 
                           cursos=cursos, 
                           profesores=profesores)
    
@app.route('/admin/asignaturas/crear', methods=['POST'])
@requiere_rol('administrador')
def crear_asignatura():
    ejecutar_modificacion(
        "INSERT INTO asignaturas (nombre, tipo, curso_id, profesor_id) VALUES (%s, %s, %s, %s)", 
        (request.form['nombre'], request.form['tipo'], request.form['curso_id'], request.form['profesor_id'])
    )
    flash('Materia creada exitosamente.', 'success')
    return redirect(url_for('admin_asignaturas'))

@app.route('/admin/asignatura/editar/<int:id_asignatura>', methods=['GET', 'POST'])
@requiere_rol('administrador')
def editar_asignatura(id_asignatura):
    asignatura = ejecutar_consulta("SELECT * FROM asignaturas WHERE id=%s", (id_asignatura,), fetch_one=True)
    if not asignatura: return redirect(url_for('admin_asignaturas'))
    if request.method == 'POST':
        ejecutar_modificacion(
            "UPDATE asignaturas SET nombre=%s, tipo=%s, curso_id=%s, profesor_id=%s WHERE id=%s", 
            (request.form['nombre'], request.form['tipo'], request.form['curso_id'], request.form['profesor_id'], id_asignatura)
        )
        flash('Materia actualizada.', 'success')
        return redirect(url_for('admin_asignaturas'))
    
    cursos = ejecutar_consulta("SELECT id, grado, anio_lectivo FROM cursos ORDER BY grado")
    profesores = ejecutar_consulta("SELECT id, nombre, apellido FROM profesores ORDER BY apellido")
    return render_template('admin_editar_asignatura.html', asignatura=asignatura, cursos=cursos, profesores=profesores)

@app.route('/admin/asignaturas/eliminar/<int:id_asignatura>', methods=['POST'])
@requiere_rol('administrador')
def eliminar_asignatura(id_asignatura):
    ejecutar_modificacion("DELETE FROM asignaturas WHERE id=%s", (id_asignatura,))
    flash('Materia eliminada.', 'success')
    return redirect(url_for('admin_asignaturas'))

@app.route('/admin/administradores')
@requiere_rol('administrador')
def admin_administradores():
    query = "SELECT a.id, a.cedula, a.nombre, a.apellido, a.cargo, u.email FROM administradores a JOIN usuarios u ON a.usuario_id = u.id ORDER BY a.apellido ASC"
    return render_template('admin_administradores.html', administradores=ejecutar_consulta(query))

@app.route('/admin/administradores/crear', methods=['POST'])
@requiere_rol('administrador')
def crear_administrador():
    cedula = request.form['cedula']
    password = request.form['password']
    nombre = request.form['nombre']
    apellido = request.form['apellido']
    email = request.form['email']
    cargo = request.form.get('cargo')
    hash_pwd = generate_password_hash(password)
    try:
        id_user = ejecutar_modificacion(
            "INSERT INTO usuarios (email, password_hash, tipo_usuario) VALUES (%s, %s, 'administrador')", 
            (email, hash_pwd), get_last_id=True
        )
        if id_user:
            try:
                import conex_bd
                conexion = conex_bd.conectar()
                cursor = conexion.cursor()
                cursor.execute(
                    "INSERT INTO administradores (usuario_id, cedula, nombre, apellido, cargo) VALUES (%s, %s, %s, %s, %s)",
                    (id_user, cedula, nombre, apellido, cargo)
                )
                conexion.commit()
                cursor.close()
                conexion.close()
                flash('Admin creado.', 'success')
            except Exception as e:
                ejecutar_modificacion("DELETE FROM usuarios WHERE id=%s", (id_user,))
                flash(f'ERROR REAL BD: {e}', 'danger')
        else:
            flash('Error: El correo ya existe.', 'danger') 
    except Exception as e:
        flash(f'Error General: {e}', 'danger')
    return redirect(url_for('admin_administradores'))

@app.route('/admin/administradores/eliminar/<int:id_admin>', methods=['POST'])
@requiere_rol('administrador')
def eliminar_administrador(id_admin): 
    data = ejecutar_consulta("SELECT usuario_id FROM administradores WHERE id=%s", (id_admin,), fetch_one=True)
    if data:
        if data['usuario_id'] == session['id_usuario']: 
            flash('No puedes borrarte a ti mismo.', 'danger')
        else:
            ejecutar_modificacion("DELETE FROM usuarios WHERE id=%s", (data['usuario_id'],))
            flash('Eliminado.', 'success')
    return redirect(url_for('admin_administradores'))

@app.route('/admin/notificaciones')
@requiere_rol('administrador')
def admin_notificaciones():
    query = """
        SELECT n.id, n.titulo, 
        -- CORRECCIÓN: Se quita el escape doble de los caracteres de formato
        DATE_FORMAT(n.fecha_creacion, '%Y-%m-%d %H:%i') as fecha_hora, 
        CONCAT(u.apellido, ', ', u.nombre) as creador,
        (SELECT COUNT(*) FROM destinatarios_notificacion dn WHERE dn.notificacion_id = n.id) as num_destinatarios
        FROM notificaciones n
        JOIN usuarios u ON n.creada_por = u.id
        ORDER BY n.fecha_creacion DESC
    """
    notificaciones = ejecutar_consulta(query)
    return render_template('monitor_notificaciones.html', notificaciones=notificaciones)
from flask import render_template, request, session, redirect, url_for, flash, jsonify
from datetime import datetime

@app.route('/api/obtener_detalles_curso/<int:curso_id>')
def api_detalles_curso(curso_id):
    try:
        estudiantes = ejecutar_consulta("""
            SELECT e.nombre, e.apellido, e.usuario_id 
            FROM estudiantes e
            JOIN estudiantes_curso ec ON e.id = ec.estudiante_id
            WHERE ec.curso_id = %s AND ec.activo = 1 AND e.usuario_id IS NOT NULL
        """, (curso_id,))
        representantes = ejecutar_consulta("""
            SELECT DISTINCT r.nombre, r.apellido, r.usuario_id 
            FROM representantes r
            JOIN estudiantes e ON e.representante_id = r.id
            JOIN estudiantes_curso ec ON e.id = ec.estudiante_id
            WHERE ec.curso_id = %s AND ec.activo = 1 AND r.usuario_id IS NOT NULL
        """, (curso_id,))
        return jsonify({
            'estudiantes': estudiantes or [],
            'representantes': representantes or []
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/profesor/notificaciones/crear', methods=['GET', 'POST'])
@requiere_rol(['profesor', 'administrador'])
def crear_notificacion():
    id_usuario = session.get('id_usuario')
    rol = session.get('rol')
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        descripcion = request.form.get('descripcion') 
        lugar = request.form.get('lugar') 
        tipo = request.form.get('tipo_notificacion') 
        est_raw = request.form.getlist('destinatarios_estudiante')
        rep_raw = request.form.getlist('destinatarios_representante')
        ids_sucios = est_raw + rep_raw
        todos_destinatarios = list(set([int(v.replace('usuario_', '')) for v in ids_sucios if v.replace('usuario_', '').isdigit()]))
        if not todos_destinatarios:
            flash('Seleccione al menos un destinatario.', 'danger')
            return redirect(url_for('crear_notificacion'))
        try:
            query_noti = "INSERT INTO notificaciones (titulo, descripcion, lugar, tipo_notificacion, fecha_hora, creada_por) VALUES (%s, %s, %s, %s, NOW(), %s)"
            notif_id = ejecutar_modificacion(query_noti, (titulo, descripcion, lugar, tipo, id_usuario), get_last_id=True)
            if notif_id:
                for u_id in todos_destinatarios:
                    ejecutar_modificacion("INSERT INTO destinatarios_notificacion (notificacion_id, usuario_id, leida) VALUES (%s, %s, 0)", (notif_id, u_id))
                flash('Notificación enviada con éxito.', 'success')
                return redirect(url_for('panel_profesor' if rol == 'profesor' else 'admin_notificaciones'))
        except Exception as e:
            flash(f'Error al procesar: {e}', 'danger')
    if rol == 'administrador':
        cursos = ejecutar_consulta("SELECT id, grado, anio_lectivo FROM cursos ORDER BY grado")
    else:
        p = ejecutar_consulta("SELECT id FROM profesores WHERE usuario_id=%s", (id_usuario,), fetch_one=True)
        id_profe = p['id'] if p else 0
        cursos = ejecutar_consulta("""
            SELECT DISTINCT c.id, c.grado, c.anio_lectivo FROM cursos c 
            LEFT JOIN asignaturas a ON c.id=a.curso_id 
            WHERE c.profesor_titular_id=%s OR a.profesor_id=%s
        """, (id_profe, id_profe))

    return render_template('enviar_notificacion.html', cursos=cursos)

@app.route('/notificacion/<int:id_notificacion>')
def ver_notificacion(id_notificacion):
    uid = session.get('id_usuario')
    if not uid: return redirect(url_for('login'))
    query_noti = """
        SELECT n.*, 
               COALESCE(CONCAT(p.nombre, ' ', p.apellido), 
                        CONCAT(a.nombre, ' ', a.apellido), 
                        'Sistema') as creador 
        FROM notificaciones n 
        LEFT JOIN usuarios u ON n.creada_por = u.id 
        LEFT JOIN profesores p ON u.id = p.usuario_id
        LEFT JOIN administradores a ON u.id = a.usuario_id
        WHERE n.id = %s
    """
    noti = ejecutar_consulta(query_noti, (id_notificacion,), fetch_one=True)
    if not noti:
        flash("La notificación ya no está disponible.", "danger")
        return redirect(url_for('panel_estudiante' if session.get('rol') == 'estudiante' else 'panel_profesor'))
    if session.get('rol') in ['estudiante', 'representante']:
        ejecutar_modificacion("""
            UPDATE destinatarios_notificacion 
            SET leida = 1, fecha_leida = NOW() 
            WHERE notificacion_id = %s AND usuario_id = %s AND leida = 0
        """, (id_notificacion, uid))
    respuesta_usuario = ejecutar_consulta("""
        SELECT estado_respuesta, observacion 
        FROM respuestas_notificacion 
        WHERE notificacion_id = %s AND usuario_id = %s
    """, (id_notificacion, uid), fetch_one=True)
    query_respuestas = """
        SELECT 
            rn.id,
            rn.estado_respuesta,
            rn.observacion,
            rn.fecha_respuesta,
            u.tipo_usuario,
            COALESCE(e.nombre, p.nombre, r.nombre, a.nombre, 'Usuario') as nombre,
            COALESCE(e.apellido, p.apellido, r.apellido, a.apellido, '') as apellido
        FROM respuestas_notificacion rn
        JOIN usuarios u ON rn.usuario_id = u.id
        LEFT JOIN estudiantes e ON u.id = e.usuario_id
        LEFT JOIN profesores p ON u.id = p.usuario_id
        LEFT JOIN representantes r ON u.id = r.usuario_id
        LEFT JOIN administradores a ON u.id = a.usuario_id
        WHERE rn.notificacion_id = %s 
        ORDER BY rn.fecha_respuesta DESC
    """
    respuestas_completas = ejecutar_consulta(query_respuestas, (id_notificacion,)) or []
    return render_template('ver_notificacion.html', 
                           notificacion=noti, 
                           respuesta_usuario=respuesta_usuario, 
                           respuestas_completas=respuestas_completas, 
                           rol_usuario=session.get('rol'))

@app.route('/guardar_respuesta', methods=['POST'])
def guardar_respuesta():
    uid = session.get('id_usuario')
    if not uid:
        return redirect(url_for('login'))
    id_noti = request.form.get('notificacion_id')
    estado = request.form.get('estado_respuesta') 
    obs = request.form.get('observacion')
    obs = obs.strip() if obs else None
    if estado not in ['asistira', 'no_asistira']:
        flash("Debes seleccionar una opción de asistencia.", "danger")
        return redirect(url_for('ver_notificacion', id_notificacion=id_noti))
    destinatario = ejecutar_consulta("""
        SELECT 1 FROM destinatarios_notificacion
        WHERE notificacion_id=%s AND usuario_id=%s
    """, (id_noti, uid), fetch_one=True)
    if not destinatario:
        flash("No tienes permiso para responder esta notificación.", "danger")
        return redirect(url_for('dashboard_router'))
    existe = ejecutar_consulta("""
        SELECT id FROM respuestas_notificacion 
        WHERE notificacion_id=%s AND usuario_id=%s
    """, (id_noti, uid), fetch_one=True)
    try:
        if existe:
            ejecutar_modificacion("""
                UPDATE respuestas_notificacion
                SET estado_respuesta=%s, observacion=%s, fecha_respuesta=NOW()
                WHERE id=%s
            """, (estado, obs, existe['id']))
            flash("Tu respuesta ha sido actualizada.", "success")
        else:
            ejecutar_modificacion("""
                INSERT INTO respuestas_notificacion
                (notificacion_id, usuario_id, estado_respuesta, observacion, fecha_respuesta)
                VALUES (%s, %s, %s, %s, NOW())
            """, (id_noti, uid, estado, obs))
            flash("Respuesta enviada correctamente.", "success") 
    except Exception as e:
        print(f"Error en BD: {e}")
        flash("Hubo un error al guardar tu respuesta.", "danger")
    return redirect(url_for('dashboard_router'))

@app.route('/panel/estudiante')
@requiere_rol('estudiante')
def panel_estudiante():
    id_user = session['id_usuario']
    datos = ejecutar_consulta("""
        SELECT e.nombre, e.apellido, e.direccion, c.grado, c.id as curso_id 
        FROM estudiantes e 
        JOIN estudiantes_curso ec ON e.id = ec.estudiante_id AND ec.activo=1 
        JOIN cursos c ON ec.curso_id=c.id 
        WHERE e.usuario_id=%s
    """, (id_user,), fetch_one=True)
    asignaturas = []
    if datos:
        asignaturas = ejecutar_consulta("""
            SELECT a.nombre, CONCAT(p.nombre, ' ', p.apellido) as profe 
            FROM asignaturas a 
            JOIN profesores p ON a.profesor_id=p.id 
            WHERE a.curso_id=%s
        """, (datos['curso_id'],))
    notis = ejecutar_consulta("""
        SELECT n.id, n.titulo, n.descripcion, IFNULL(n.tipo_notificacion, 'General') as tipo, 
               dn.leida, n.fecha_hora AS fecha_creacion
        FROM notificaciones n 
        JOIN destinatarios_notificacion dn ON n.id = dn.notificacion_id 
        WHERE dn.usuario_id = %s ORDER BY n.fecha_hora DESC
    """, (id_user,)) or []
    return render_template('panel_estudiante.html', 
                           datos_especificos=datos, 
                           notificaciones=notis, 
                           asignaturas=asignaturas)
    
@app.route('/estudiante/notificacion/eliminar/<int:id>', methods=['POST'])
@requiere_rol('estudiante')
def eliminar_notificacion_estudiante(id):
    id_usuario = session.get('user_id')    
    try:
        query = "DELETE FROM destinatarios_notificacion WHERE notificacion_id = %s AND usuario_id = %s"
        ejecutar_consulta(query, (id, id_usuario))  
        print(f"DEBUG: Intento borrar noti {id} para usuario {id_usuario}")
        flash('Notificación eliminada.', 'success')
    except Exception as e:
        print(f"ERROR EN SQL: {e}")
        flash('Error al eliminar.', 'danger')
    return redirect(url_for('panel_estudiante'))

@app.route('/panel/profesor') 
@requiere_rol('profesor')
def panel_profesor(): 
    id_user = session.get('id_usuario')
    query_perfil = """
        SELECT p.*, u.email 
        FROM profesores p 
        JOIN usuarios u ON p.usuario_id = u.id 
        WHERE p.usuario_id = %s
    """
    profe = ejecutar_consulta(query_perfil, (id_user,), fetch_one=True)
    if not profe:
        flash('No se encontraron datos del profesor.', 'danger')
        return redirect(url_for('logout'))
    query_clases = """
        SELECT a.nombre, a.tipo, c.grado, c.anio_lectivo
        FROM asignaturas a 
        JOIN cursos c ON a.curso_id = c.id 
        WHERE a.profesor_id = %s
        ORDER BY c.grado ASC
    """
    clases = ejecutar_consulta(query_clases, (profe['id'],)) or []
    query_notis = """
        SELECT n.id, n.titulo, n.descripcion, n.fecha_hora,
        (SELECT COUNT(*) FROM destinatarios_notificacion WHERE notificacion_id = n.id) as total 
        FROM notificaciones n 
        WHERE n.creada_por = %s 
        ORDER BY n.fecha_hora DESC
    """
    notis = ejecutar_consulta(query_notis, (id_user,)) or []
    return render_template('panel_profesor.html', 
                           profesor=profe, 
                           clases=clases, 
                           notificaciones=notis)

@app.route('/admin/notificaciones/eliminar/<int:id_notificacion>', methods=['POST'])
@requiere_rol(['administrador', 'profesor'])
def eliminar_notificacion(id_notificacion):
    try:
        ejecutar_modificacion("DELETE FROM respuestas_notificacion WHERE notificacion_id = %s", (id_notificacion,))
        ejecutar_modificacion("DELETE FROM destinatarios_notificacion WHERE notificacion_id = %s", (id_notificacion,))
        ejecutar_modificacion("DELETE FROM notificaciones WHERE id = %s", (id_notificacion,))
        flash('Notificación y registros asociados eliminados con éxito.', 'success')
    except Exception as e:
        flash(f'Error al eliminar: {str(e)}', 'danger')
    rol = session.get('rol', '').lower()
    if rol == 'profesor':
        return redirect(url_for('panel_profesor'))
    else:
        return redirect(url_for('admin_notificaciones'))
    
@app.route('/panel/representante')
@requiere_rol('representante')
def panel_representante():
    id_usuario = session.get('id_usuario')
    if not id_usuario:
        return redirect(url_for('login'))
    rep_data = ejecutar_consulta("SELECT id FROM representantes WHERE usuario_id = %s", (id_usuario,), fetch_one=True) 
    hijos = []
    if rep_data:
        rep_id = rep_data['id']
        query_hijos = """
            SELECT e.nombre, e.apellido, e.cedula, 
                   COALESCE(c.grado, 'No asignado') AS curso_nombre
            FROM estudiantes e
            LEFT JOIN estudiantes_curso ec ON e.id = ec.estudiante_id
            LEFT JOIN cursos c ON ec.curso_id = c.id
            WHERE e.representante_id = %s
        """
        hijos = ejecutar_consulta(query_hijos, (rep_id,)) or []
    query_notis = """
        SELECT n.id, n.titulo, n.descripcion, n.fecha_creacion, dn.leida
        FROM notificaciones n
        JOIN destinatarios_notificacion dn ON n.id = dn.notificacion_id
        WHERE dn.usuario_id = %s
        ORDER BY n.fecha_creacion DESC
    """
    notis = ejecutar_consulta(query_notis, (id_usuario,)) or []
    return render_template('panel_representante.html', 
                           nombre_usuario=session.get('nombre'), 
                           hijos=hijos, 
                           notificaciones=notis)
import os

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))