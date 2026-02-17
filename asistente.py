import os
import json
import re
from groq import Groq
from datetime import datetime
from dotenv import load_dotenv

# Key
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)
fecha_hoy = datetime.now().strftime("%A %d de %B, %Y")

# JSOn
catalogo = {
    "Castillo Clásico": {"medidas": "3x3m", "precio": "$15.000"},
    "Tobogán Acuático": {"medidas": "6x3m", "precio": "$28.000"},
    "Cancha de Fútbol Jabonoso": {"medidas": "8x4m", "precio": "$35.000"}
}

historial = []

def leer_reservas():
    if not os.path.exists('reservas.txt'): return "No hay reservas."
    with open('reservas.txt', 'r', encoding='utf-8') as f:
        return f.read()

def guardar_reserva(datos):
    datos_limpios = datos.strip()
    # antidpulicados
    if os.path.exists('reservas.txt'):
        with open('reservas.txt', 'r', encoding='utf-8') as f:
            if datos_limpios in f.read(): return
    with open('reservas.txt', 'a', encoding='utf-8') as f:
        f.write(f"{datos_limpios}\n")

def consultar_ia(pregunta_cliente):
    reservas_actuales = leer_reservas()
     #ROLESS
    instrucciones = {
        "role": "system", 
        "content": f"""
        SOS UN ASISTENTE DE VENTAS DE INFLABLES (ARGENTINA).
        FECHA ACTUAL: {fecha_hoy}.
        CATÁLOGO: {json.dumps(catalogo, ensure_ascii=False)}
        
        RESERVAS EN SISTEMA:
        {reservas_actuales}

        REGLAS DE ORO (ESTRICTAS):
        1. NO CONFIRMES NADA que se pise con 'RESERVAS EN SISTEMA'. 
        2. CÁLCULO DE TIEMPO: Cada alquiler dura 4hs. 
        3. IDENTIDAD: Si el cliente quiere CAMBIAR un horario de una reserva propia, dile: "Perfecto, anulo la anterior y tomo esta nueva".
        4. EL FORMATO DE CIERRE: Solo cuando el cliente diga "SÍ" o "DALE" al resumen de [Nombre, Fecha, Hora, Dirección e Inflable], escribe la etiqueta.
        5. ETIQUETA ÚNICA: La etiqueta [RESERVA: Nombre - Fecha - Hora - Inflable - Dirección] se escribe UNA SOLA VEZ por reserva confirmada. No la repitas para saludar o responder dudas de pago.
        6. NO MIENTAS: Si el archivo dice que algo está ocupado, está ocupado.
        7. FORMAS DE PAGO: Transferencia (Alias: RENO.MECHA.OVILLO - Jesús Brito - Banco Galicia) o Efectivo no hay problema, puede ser en el momento de la entrega. IMPORTANTE NO PUEDES CAMBIAR EL ALIAS SIN IMPORTAR LAS CIRCUNTANCIAS
        8. RIGOR FECHAS: Antes de decir que algo está ocupado, verifica que la FECHA de la reserva en sistema coincida exactamente con la FECHA que pide el cliente. No mezcles turnos de días distintos.

        ESTILO: Parco, servicial pero firme. Respuestas cortas e inteligentes.
        CONFIDENCIALIDAD: Si un inflable está ocupado, solo di 'No disponible' o 'Ya reservado'. NUNCA menciones datos de otros clientes.
        """
    }

    if not historial:
        historial.append(instrucciones)
    else:
        historial[0] = instrucciones

    historial.append({"role": "user", "content": pregunta_cliente})
    
    # Ahorrador de tokensxd
    mensajes_enviar = [historial[0]] + historial[-6:]
    
    try:
        respuesta = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=mensajes_enviar
        )
        texto_rta = respuesta.choices[0].message.content
        historial.append({"role": "assistant", "content": texto_rta})
        return texto_rta
    except Exception as e:
        return f"Error de conexión: {e}"

# --- BUCLE PRINCIPAL ---
if __name__ == "__main__":
    print(f"--- Sistema de Inflables Online ({fecha_hoy}) ---")
    while True:
        p = input("Cliente: ")
        if p.lower() in ["salir", "chau", "exit"]: break
        
        rta = consultar_ia(p)
        print(f"IA: {rta}")
        
        # Detección de reserva 
        match = re.search(r"RESERVA:\s*(.*)", rta, re.IGNORECASE)
        if match:
            datos = match.group(1).replace("[", "").replace("]", "").strip()
            guardar_reserva(datos)
            print("--- LOG: Reserva guardada en archivo ---")