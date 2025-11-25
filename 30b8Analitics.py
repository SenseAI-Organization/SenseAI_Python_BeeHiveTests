"""
Análisis detallado de logs para el dispositivo 30b8
Analiza conexiones BLE, envío de datos, errores y estadísticas específicas
"""

import re
from datetime import datetime
from collections import defaultdict

def analizar_dispositivo_30b8(archivo_log):
    """
    Analiza el archivo de log buscando actividad del dispositivo 30b8
    
    Returns:
        dict: Diccionario con estadísticas detalladas
    """
    stats = {
        'conexiones_exitosas': 0,
        'conexiones_fallidas': 0,
        'desconexiones': 0,
        'mensajes_enviados_ble': 0,
        'datos_leidos': 0,
        'datos_no_enviados': 0,
        'datos_temperatura': [],
        'datos_humedad': [],
        'datos_bateria': [],
        'errores': [],
        'timestamps': [],
        'razones_desconexion': defaultdict(int),
        'mac_address': '30b8'
    }
    
    # Variables para rastrear estado
    conexion_activa = False
    ultima_conexion_tiempo = None
    
    try:
        with open(archivo_log, 'r', encoding='utf-8', errors='ignore') as f:
            for num_linea, linea in enumerate(f, 1):
                # Extraer timestamp si existe
                timestamp_match = re.search(r'I \((\d+)\)', linea)
                timestamp = int(timestamp_match.group(1)) if timestamp_match else None
                
                # Buscar MAC 30b8 o 30b9 (última parte de la MAC completa)
                if '30b8' in linea.lower() or '30b9' in linea.lower():
                    
                    # Conexión del cliente
                    if 'Client connected' in linea and 'MAC: cc:ba:97:30:30:b8' in linea:
                        stats['conexiones_exitosas'] += 1
                        conexion_activa = True
                        ultima_conexion_tiempo = timestamp
                        if timestamp:
                            stats['timestamps'].append(('conexion', timestamp))
                    
                    # Desconexión del cliente
                    if 'Client disconnected' in linea:
                        stats['desconexiones'] += 1
                        conexion_activa = False
                        # Extraer razón de desconexión
                        razon_match = re.search(r'reason=(\d+)', linea)
                        if razon_match:
                            razon = razon_match.group(1)
                            stats['razones_desconexion'][f'Razón {razon}'] += 1
                        if timestamp:
                            stats['timestamps'].append(('desconexion', timestamp))
                    
                    # Mensajes enviados por BLE (identificados por "Payload to send")
                    if 'Payload to send' in linea and '"mac":"30b8"' in linea:
                        stats['mensajes_enviados_ble'] += 1
                    
                    # Extraer datos del sensor (cuenta como dato leído)
                    if '"mac":"30b8"' in linea:
                        # Contar como dato leído solo si contiene datos del sensor
                        temp_match = re.search(r'"t":([\d.]+)', linea)
                        hum_match = re.search(r'"h":([\d.]+)', linea)
                        bat_match = re.search(r'"b":([\d.]+)', linea)
                        
                        if temp_match or hum_match or bat_match:
                            stats['datos_leidos'] += 1
                            
                            # Solo contar como no enviado si NO tiene "Payload to send" en la misma línea
                            if 'Payload to send' not in linea:
                                stats['datos_no_enviados'] += 1
                        
                        if temp_match:
                            stats['datos_temperatura'].append(float(temp_match.group(1)))
                        if hum_match:
                            stats['datos_humedad'].append(float(hum_match.group(1)))
                        if bat_match:
                            stats['datos_bateria'].append(float(bat_match.group(1)))
                
                # Errores relacionados con el contexto actual
                if conexion_activa or '30b8' in linea.lower():
                    if 'Error' in linea or 'Failed' in linea or 'ERROR' in linea:
                        stats['errores'].append((num_linea, linea.strip()))
    
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo {archivo_log}")
        return None
    except Exception as e:
        print(f"Error al leer el archivo: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    return stats


def calcular_estadisticas(datos):
    """Calcula estadísticas básicas de una lista de datos"""
    if not datos:
        return None
    return {
        'min': min(datos),
        'max': max(datos),
        'promedio': sum(datos) / len(datos),
        'total': len(datos)
    }


def mostrar_resultados(stats):
    """Muestra los resultados del análisis de forma legible"""
    if stats is None:
        return
    
    print("=" * 70)
    print(f"ANÁLISIS DETALLADO - DISPOSITIVO {stats['mac_address'].upper()}")
    print("=" * 70)
    print()
    
    # Estado de conexión
    print("🔌 ESTADO DE CONEXIÓN BLE:")
    print(f"   • Conexiones exitosas:     {stats['conexiones_exitosas']}")
    print(f"   • Desconexiones:           {stats['desconexiones']}")
    
    if stats['conexiones_exitosas'] > 0:
        print(f"   • Estado:                  ✅ SE LOGRÓ CONECTAR")
    else:
        print(f"   • Estado:                  ❌ NO SE PUDO CONECTAR")
    
    if stats['razones_desconexion']:
        print(f"\n   Razones de desconexión:")
        for razon, count in stats['razones_desconexion'].items():
            print(f"      - {razon}: {count} veces")
    print()
    
    # Mensajes enviados por BLE
    print("📡 TRANSMISIÓN DE DATOS BLE:")
    print(f"   • Datos leídos del sensor:   {stats['datos_leidos']}")
    print(f"   • Mensajes enviados por BLE: {stats['mensajes_enviados_ble']}")
    print(f"   • Datos NO enviados por BLE: {stats['datos_no_enviados']}")
    
    if stats['mensajes_enviados_ble'] > 0:
        print(f"   • Estado:                    ✅ SE ENVIARON DATOS")
        if stats['datos_leidos'] > 0:
            tasa_envio = (stats['mensajes_enviados_ble'] / stats['datos_leidos']) * 100
            print(f"   • Tasa de envío exitoso:     {tasa_envio:.1f}%")
    else:
        print(f"   • Estado:                    ❌ NO SE ENVIARON DATOS")
    
    if stats['datos_no_enviados'] > 0:
        print(f"\n   ⚠️  ADVERTENCIA: {stats['datos_no_enviados']} lecturas NO se enviaron por BLE")
    print()
    
    # Datos del sensor
    print("🌡️  DATOS DEL SENSOR:")
    
    temp_stats = calcular_estadisticas(stats['datos_temperatura'])
    if temp_stats:
        print(f"   Temperatura:")
        print(f"      - Mínima:    {temp_stats['min']:.2f}°C")
        print(f"      - Máxima:    {temp_stats['max']:.2f}°C")
        print(f"      - Promedio:  {temp_stats['promedio']:.2f}°C")
        print(f"      - Lecturas:  {temp_stats['total']}")
    
    hum_stats = calcular_estadisticas(stats['datos_humedad'])
    if hum_stats:
        print(f"\n   Humedad:")
        print(f"      - Mínima:    {hum_stats['min']:.2f}%")
        print(f"      - Máxima:    {hum_stats['max']:.2f}%")
        print(f"      - Promedio:  {hum_stats['promedio']:.2f}%")
        print(f"      - Lecturas:  {hum_stats['total']}")
    
    bat_stats = calcular_estadisticas(stats['datos_bateria'])
    if bat_stats:
        print(f"\n   Batería:")
        print(f"      - Mínima:    {bat_stats['min']:.2f}V")
        print(f"      - Máxima:    {bat_stats['max']:.2f}V")
        print(f"      - Promedio:  {bat_stats['promedio']:.2f}V")
        print(f"      - Lecturas:  {bat_stats['total']}")
    print()
    
    # Errores
    if stats['errores']:
        print("⚠️  ERRORES DETECTADOS:")
        print(f"   Total de errores: {len(stats['errores'])}")
        print(f"\n   Primeros 5 errores encontrados:")
        for num_linea, error in stats['errores'][:5]:
            print(f"      Línea {num_linea}: {error[:80]}...")
        if len(stats['errores']) > 5:
            print(f"      ... y {len(stats['errores']) - 5} errores más")
        print()
    
    # Resumen final
    print("=" * 70)
    print("📊 RESUMEN:")
    if stats['conexiones_exitosas'] > 0:
        print(f"   ✅ El dispositivo 30b8 SE CONECTÓ EXITOSAMENTE {stats['conexiones_exitosas']} vez/veces")
        if stats['mensajes_enviados_ble'] > 0:
            print(f"   ✅ Envió {stats['mensajes_enviados_ble']} de {stats['datos_leidos']} mensajes por BLE")
            if stats['datos_no_enviados'] > 0:
                print(f"   ⚠️  {stats['datos_no_enviados']} lecturas NO se lograron enviar")
        else:
            print(f"   ⚠️  Se conectó pero NO envió mensajes")
            if stats['datos_leidos'] > 0:
                print(f"   ⚠️  Se tomaron {stats['datos_leidos']} lecturas pero NO se enviaron")
    else:
        print(f"   ❌ El dispositivo 30b8 NO LOGRÓ CONECTARSE")
        if stats['datos_leidos'] > 0:
            print(f"   ℹ️  Se detectaron {stats['datos_leidos']} lecturas de datos")
            print(f"   ⚠️  {stats['datos_no_enviados']} lecturas NO se enviaron por BLE")
        else:
            print(f"   ℹ️  No se detectaron lecturas de datos")
    print("=" * 70)
    print()


def main():
    """Función principal"""
    archivo_log = '30b8.txt'
    
    print("Analizando logs del dispositivo 30b8...")
    print(f"Archivo: {archivo_log}")
    print()
    
    stats = analizar_dispositivo_30b8(archivo_log)
    mostrar_resultados(stats)


if __name__ == '__main__':
    main()
