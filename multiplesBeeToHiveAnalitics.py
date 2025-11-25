"""
Análisis de logs BLE/SD/MQTT del sistema HIVE_FIRST_STEPS
Cuenta mensajes BLE recibidos, guardados en SD y enviados a MQTT
"""

import re
from collections import defaultdict

def analizar_log(archivo_log):
    """
    Analiza el archivo de log y extrae estadísticas
    
    Returns:
        dict: Diccionario con las estadísticas
    """
    stats = {
        'ble_recibidos': 0,
        'ble_procesados': 0,
        'sd_errores': 0,
        'sd_exitosos': 0,
        'mqtt_publicados': 0,
        'mqtt_conectado': 0,
        'mensajes_por_mac': defaultdict(int)
    }
    
    try:
        with open(archivo_log, 'r', encoding='utf-8') as f:
            for linea in f:
                # Mensajes BLE recibidos
                if 'BLEServer: Processing JSON command from client' in linea:
                    stats['ble_recibidos'] += 1
                    # Extraer MAC del JSON
                    match = re.search(r'"mac":"([^"]+)"', linea)
                    if match:
                        mac = match.group(1)
                        stats['mensajes_por_mac'][mac] += 1
                
                # Mensajes procesados
                if 'HIVE_FIRST_STEPS: Processing:' in linea:
                    stats['ble_procesados'] += 1
                
                # Errores de SD
                if 'HIVE_FIRST_STEPS: Failed to save to SD' in linea:
                    stats['sd_errores'] += 1
                
                # MQTT publicados
                if 'HIVE_FIRST_STEPS: Published to AWS' in linea:
                    stats['mqtt_publicados'] += 1
                
                # MQTT conectado
                if 'awsHandler: AWS MQTT Client connected successfully' in linea:
                    stats['mqtt_conectado'] += 1
    
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo {archivo_log}")
        return None
    except Exception as e:
        print(f"Error al leer el archivo: {e}")
        return None
    
    # Calcular SD exitosos (procesados - errores)
    stats['sd_exitosos'] = stats['ble_procesados'] - stats['sd_errores']
    
    return stats


def mostrar_resultados(stats):
    """Muestra los resultados del análisis de forma legible"""
    if stats is None:
        return
    
    print("=" * 60)
    print("ANÁLISIS DE LOGS - SISTEMA HIVE_FIRST_STEPS")
    print("=" * 60)
    print()
    print(f"📡 MENSAJES BLE:")
    print(f"   • Recibidos por BLE:      {stats['ble_recibidos']}")
    print(f"   • Procesados:             {stats['ble_procesados']}")
    print()
    print(f"💾 ALMACENAMIENTO SD:")
    print(f"   • Guardados exitosamente: {stats['sd_exitosos']}")
    print(f"   • Errores al guardar:     {stats['sd_errores']}")
    if stats['ble_procesados'] > 0:
        tasa_error = (stats['sd_errores'] / stats['ble_procesados']) * 100
        print(f"   • Tasa de error:          {tasa_error:.1f}%")
    print()
    print(f"☁️  MQTT/AWS:")
    print(f"   • Publicados a AWS:       {stats['mqtt_publicados']}")
    print(f"   • Conexiones exitosas:    {stats['mqtt_conectado']}")
    print()
    
    if stats['mensajes_por_mac']:
        print(f"📊 MENSAJES POR DISPOSITIVO (MAC):")
        for mac, count in sorted(stats['mensajes_por_mac'].items(), 
                                 key=lambda x: x[1], reverse=True):
            print(f"   • {mac}: {count} mensajes")
    
    print()
    print("=" * 60)
    print()
    
    # Resumen de tasas
    if stats['ble_recibidos'] > 0:
        print("📈 TASAS DE ÉXITO:")
        tasa_sd = (stats['sd_exitosos'] / stats['ble_recibidos']) * 100
        tasa_mqtt = (stats['mqtt_publicados'] / stats['ble_recibidos']) * 100
        print(f"   • Guardado en SD:  {tasa_sd:.1f}% ({stats['sd_exitosos']}/{stats['ble_recibidos']})")
        print(f"   • Publicado MQTT:  {tasa_mqtt:.1f}% ({stats['mqtt_publicados']}/{stats['ble_recibidos']})")
        print()


def main():
    """Función principal"""
    archivo_log = 'MultiplesBeeToHive4.txt'
    
    print("Analizando archivo de log...")
    print(f"Archivo: {archivo_log}")
    print()
    
    stats = analizar_log(archivo_log)
    mostrar_resultados(stats)


if __name__ == '__main__':
    main()
