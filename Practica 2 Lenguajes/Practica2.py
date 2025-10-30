import csv
import json
from datetime import datetime
from collections import defaultdict
import os

# === Definir rutas ===
carpeta_script = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_ENTRADA = os.path.join(carpeta_script, "actividad_2.csv")
CARPETA_SALIDA = os.path.join(carpeta_script, "salida")
os.makedirs(CARPETA_SALIDA, exist_ok=True)

# === Inicializar contadores ===

conteo_dias = defaultdict(int)
conteo_campeones = defaultdict(int)
conteo_fines = defaultdict(int)
entrenamientos_por_dia = defaultdict(lambda: defaultdict(int))

# Inicializar variables auxiliares de fechas:

fecha_min = None
fecha_max = None
total_registros = 0

# === 1. Leer y procesar el archivo CSV ===
with open(ARCHIVO_ENTRADA, newline='', encoding='utf-8') as f:
    lector = csv.DictReader(f)

    for fila in lector:
        total_registros += 1

        # Convertir la fecha de texto a objeto datetime (sin segundos)
        fecha = datetime.strptime(fila["timestamp"], "%Y-%m-%d %H:%M")

        # === 2. Identificar el día de la semana ===
        dia_semana = fecha.strftime("%A")  
        campeon = fila["campeon"]

        # Registrar fechas mínima y máxima 
        if fecha_min is None or fecha < fecha_min:
            fecha_min = fecha
        if fecha_max is None or fecha > fecha_max:
            fecha_max = fecha

        # === 3. Contar entrenamientos por día y campeón ===
        conteo_dias[dia_semana] += 1
        conteo_campeones[campeon] += 1
        entrenamientos_por_dia[dia_semana][campeon] += 1

        # Contar entrenamientos de fines de semana 
        if dia_semana in ["Saturday", "Sunday"]:
            conteo_fines[campeon] += 1

# === 4. Calcular días entre el primer y último entrenamiento ===
dias_entre = (fecha_max - fecha_min).days if fecha_min and fecha_max else 0

# === 5. Identificar día o días con más sesiones ===
max_sesiones = max(conteo_dias.values()) if conteo_dias else 0
dias_mas_sesiones = [d for d, c in conteo_dias.items() if c == max_sesiones]

# === 6. Determinar campeón que más entrenó ===
campeon_mas_entreno = max(conteo_campeones, key=conteo_campeones.get) if conteo_campeones else "Ninguno"

# === 7. Campeón que más entrena los fines de semana ===
campeon_finde = max(conteo_fines, key=conteo_fines.get) if conteo_fines else "Ninguno"

# === 8. Calcular promedio de entrenamientos por día ===
cantidad_semanas = (dias_entre / 7) or 1  # Evita división por cero
promedios = {dia: round(cant / cantidad_semanas, 2) for dia, cant in conteo_dias.items()}

# === Aplicación de map, filter y lambda ===
#  map: transformar nombres de días a minúsculas
dias_mas_sesiones = list(map(lambda d: d.lower(), dias_mas_sesiones))

# filter: obtener campeones que entrenaron más de 2 veces
campeones_frecuentes = dict(filter(lambda par: par[1] > 2, conteo_campeones.items()))

# sorted con lambda: ordenar los campeones frecuentes de mayor a menor cantidad
ranking_campeones = sorted(campeones_frecuentes.items(), key=lambda x: x[1], reverse=True)


# === 9. Crear archivos de salida ===

# --- CSV: entrenamientos por campeón ---
ruta_csv = os.path.join(CARPETA_SALIDA, "entrenamientos_por_campeon.csv")
ranking_campeones = sorted(conteo_campeones.items(), key=lambda x: x[1], reverse=True)

with open(ruta_csv, "w", newline='', encoding="utf-8") as salida_csv:
    escritor = csv.writer(salida_csv)
    escritor.writerow(["campeon", "cantidad_entrenamientos"])
    for campeon, cantidad in ranking_campeones:
        escritor.writerow([campeon, cantidad])

# --- JSON: resumen general ---
entrenamientos_por_dia = {dia: dict(campeones) for dia, campeones in entrenamientos_por_dia.items()}

resumen = {
    "total_registros": total_registros,
    "dias_entre_primero_y_ultimo": dias_entre,
    "dias_mas_sesiones": dias_mas_sesiones,
    "campeon_mas_entreno": campeon_mas_entreno,
    "campeon_fines_de_semana": campeon_finde,
    "promedio_por_dia": promedios,
    "entrenamientos_por_dia": entrenamientos_por_dia
}

ruta_json = os.path.join(CARPETA_SALIDA, "resumen.json")
with open(ruta_json, "w", encoding="utf-8") as salida_json:
    json.dump(resumen, salida_json, indent=4, ensure_ascii=False)

# === Mostrar resultados finales en consola ===
print("RESULTADOS")
print("-" * 50)
print(f"Total de registros: {total_registros}")
print(f"Días entre primer y último entrenamiento: {dias_entre}")
print(f"Días con más sesiones: {dias_mas_sesiones} ({max_sesiones} sesiones)")
print(f"Campeón que más entrenó: {campeon_mas_entreno}")
print(f"Campeón que más entrena los fines de semana: {campeon_finde}")
print(f"Promedio de entrenamientos por día: {promedios}")
print("\nArchivos generados en la carpeta 'salida':")
print(" - entrenamientos_por_campeon.csv")
print(" - resumen.json")