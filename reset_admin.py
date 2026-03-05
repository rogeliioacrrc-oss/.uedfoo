from werkzeug.security import generate_password_hash
import conex_bd

def arreglar_admin():
    print("Iniciando reparación del Administrador...")
    
    conexion = conex_bd.conectar()
    cursor = conexion.cursor()
    
    try:
        # 1. LIMPIEZA: Borramos cualquier rastro del admin anterior para evitar conflictos
        print("Eliminando usuario antiguo...")
        cursor.execute("DELETE FROM administradores WHERE cedula = '0702553207'")
        cursor.execute("DELETE FROM usuarios WHERE email = 'admin@sistema.com'")
        
        # 2. CREAR USUARIO (Login)
        # Generamos la contraseña '12345' con la encriptación EXACTA de tu sistema
        password_encriptada = generate_password_hash("12345")
        
        print("Creando credenciales de acceso...")
        sql_user = "INSERT INTO usuarios (email, password_hash, tipo_usuario, activo) VALUES (%s, %s, 'administrador', 1)"
        cursor.execute(sql_user, ('admin@sistema.com', password_encriptada))
        
        id_nuevo_usuario = cursor.lastrowid # Capturamos el ID nuevo
        
        # 3. CREAR PERFIL (Datos Personales)
        print(f"Vinculando perfil al ID: {id_nuevo_usuario}...")
        sql_admin = """
            INSERT INTO administradores (usuario_id, cedula, nombre, apellido, cargo) 
            VALUES (%s, %s, %s, %s, %s)
        """
        # Aquí ponemos TUS datos
        cursor.execute(sql_admin, (id_nuevo_usuario, '0702553207', 'Admin', 'Principal', 'Rectorado'))
        
        conexion.commit()
        print("\n✅ ¡ÉXITO! Usuario creado correctamente.")
        print("---------------------------------------")
        print("Usuario (Cédula): 0702553207")
        print("Contraseña:       12345")
        print("---------------------------------------")
        
    except Exception as e:
        conexion.rollback()
        print(f"\n❌ Error: {e}")
    finally:
        cursor.close()
        conexion.close()

if __name__ == "__main__":
    arreglar_admin()