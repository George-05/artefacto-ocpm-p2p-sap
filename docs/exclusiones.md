# Registros excluidos con motivo (RF-10)

**Pendiente:** este archivo lo genera `src/quality/controles.py` al ejecutar `python run_all.py`
con las exportaciones reales en `data/raw/`. Todavía no hay datos reales, así que no hay
exclusiones que registrar.

Ejemplo del formato, con datos sintéticos de prueba: `evidence/EV-006_exclusiones_SINTETICO.md`.

Motivos posibles (lista cerrada):

| Motivo | ¿Cuenta como evento faltante en I6? |
|---|---|
| Duplicado exacto | No (es una fila repetida, no un evento distinto) |
| Fuera del periodo 2025 | No (fuera del alcance) |
| Cabecera … fuera del periodo o ausente | No |
| Modificación fuera del mapeo (sin objeto del P2P) | No |
| Marca de tiempo nula o inválida | Sí |
| Evento sin objeto | Sí |
