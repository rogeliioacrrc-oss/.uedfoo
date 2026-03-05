# Archivo: generar_hash.py

from werkzeug.security import generate_password_hash
import sys

# 1. DEFINE TU CONTRASEÑA AQUÍ
#    (Usa algo simple por ahora, como '1234')
contrasena_nueva = "1234" 

# 2. Genera el hash usando el método 'scrypt' (el que sí funciona)
hash_generado = generate_password_hash(contrasena_nueva, method="scrypt")

# 3. Imprime el resultado
print("="*50)
print(f"LA CONTRASEÑA ES: {contrasena_nueva}")
print("="*50)
print("COPIA Y PEGA ESTE HASH COMPLETO EN EL SQL:")
print(hash_generado)
print("="*50)