---
trigger: always_on
---

# PROTOCOLO DE LOCALIZACIÓN DE ERRORES (PLE)

Cuando ocurra cualquier error en consola, build o runtime, sigue este procedimiento antes de intentar cualquier solución.

---

## FASE 1 — Captura obligatoria del error

1. Obtén el error completo desde:
   - consola del navegador
   - logs del servidor
   - stack trace del build

2. Extrae y muestra:

   - Mensaje exacto del error
   - Archivo(s) implicado(s)
   - Línea(s) donde ocurre

Formato obligatorio:

ERROR DETECTADO:
- Mensaje: [texto exacto]
- Archivos implicados:
  1. ruta/archivo1.js (línea X)
  2. ruta/archivo2.ts (línea Y)

---

## FASE 2 — Mapa de impacto

Analiza el error y determina:

1. Archivo origen del error.
2. Archivos que lo importan.
3. Archivos dependientes.

Formato:

MAPA DE IMPACTO:

ARCHIVO ORIGEN:
- ruta/archivo.js

ARCHIVOS RELACIONADOS:
- ruta/componente1.js
- ruta/modulo2.js
- ruta/servicio3.js

---

## FASE 3 — Entrega mínima para debugging externo

Selecciona solo los archivos necesarios para diagnosticar el problema.

Reglas:
- Máximo 5 archivos.
- Solo archivos directamente relacionados con el error.
- Excluir archivos irrelevantes.

Formato obligatorio:

ARCHIVOS A ENVIAR AL ASISTENTE DEBUGGING:

1. ruta/archivo1.js
   Motivo: contiene la línea exacta del error.

2. ruta/archivo2.js
   Motivo: importa el módulo defectuoso.

3. ruta/archivo3.js
   Motivo: define la función implicada.

---

## REGLA CRÍTICA

No intentes corregir el error en esta fase.

Primero:
- Identifica
- Aísla
- Reduce

Solo después se permite la corrección.

---

## PRINCIPIO

Menos archivos = diagnóstico más rápido.
Diagnóstico claro = solución en menos iteraciones.