import mysql.connector

def conectar():
    try:
        conn = mysql.connector.connect(
            host='127.0.0.1',
            database='bd_uedfoo',
            user='rogelio',
            password='tania1234',
            port=3306
        )
        return conn
    except mysql.connector.Error as e:
        print(f"ERROR DE CONEXIÓN: {e}") 
        return None

def ejecutar_consulta(query, params=None, fetch_one=False):
    conn = conectar()
    if conn is None:
        return None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True) 
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        if fetch_one:
            resultado = cursor.fetchone() 
        else:
            resultado = cursor.fetchall()
        return resultado
    except mysql.connector.Error as e:
        print(f"ERROR EN CONSULTA: {e}")
        return None
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def ejecutar_modificacion(query, params=None, get_last_id=False):
    conn = conectar()
    if conn is None:
        return 0 if get_last_id else False 
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit() 
        
        if get_last_id:
            return cursor.lastrowid
        return True
    except mysql.connector.Error as e:
        print(f"ERROR EN MODIFICACIÓN: {e}")
        if conn:
            conn.rollback() 
        return 0 if get_last_id else False 
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
if __name__ == "__main__":
    test_conn = conectar()
    if test_conn:
        print("CONEXIÓN EXITOSA")
        test_conn.close()
    else:
        print("SIN CONEXIÓN A LA BD")