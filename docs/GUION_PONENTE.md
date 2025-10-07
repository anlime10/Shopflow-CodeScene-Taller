# Guión del Ponente: Explicación (7 min) + Supervisión de la Práctica (40 min)

Formato de la sesión:
- **Bloque A (7 minutos)**: tú explicas el contexto, enseñas el diagnóstico en **CodeScene Community** y das las instrucciones de arranque.
- **Bloque B (40 minutos)**: los compañeros realizan la práctica de forma autónoma siguiendo [GUIA_TALLER_ALUMNOS.md](GUIA_TALLER_ALUMNOS.md) mientras tú supervisas el aula y aseguras que todo fluya sin bloqueos.

---

## 1. Preparación ANTES del día de clase (15 min) — Con **CodeScene Community (gratis)**

> **Requisito clave del plan gratuito (CodeScene Community):**
> - **El repositorio en GitHub DEBE ser PÚBLICO** (el plan Community no analiza repos privados).
> - **Qué SÍ incluye gratis** y vamos a usar: *Hotspots*, *Code Health*, *Change Coupling*, *Knowledge Distribution / Former Contributors*, *Pull Request Integration* (Quality Gate en repos públicos) y la extensión local de VS Code.
> - **Qué evitar** (es de planes Standard/Pro): repos privados, integraciones con Jira/PM y botones de refactorización automática con IA (*ACE*).

1. **Sube el repositorio PÚBLICO a GitHub** (manteniendo intacto el historial de 38 commits, sin `squash`):
   ```bash
   git remote add origin https://github.com/<TU_USUARIO>/shopflow-codescene-taller.git
   git push -u origin main
   git push -u origin demo/refactored
   ```
2. **Conecta el repo en CodeScene Community** (`https://codescene.io` → *Sign in with GitHub* → plan gratuito **Community**):
   - Selecciona tu repositorio **público** `shopflow-codescene-taller` (rama `main`) y ejecuta el análisis (~30 segundos).
   - Verifica las vistas que enseñarás en tus 7 minutos: **Hotspots / Code Health**, **Change Coupling** y **Knowledge Distribution** (donde `legacy_report_exporter.py` aparece bajo `Carlos Mendez`).
   - Activa **Pull Request Integration** (incluida gratis en Community para repos públicos) y abre una PR de `demo/refactored` → `main` dejándola **abierta** sin fusionar, para mostrar el comentario automático del *Quality Gate* de CodeScene.
3. **Ten abiertas 3 pestañas en el navegador antes de empezar tus 7 minutos**:
   - Pestaña 1: **CodeScene Community → Hotspot Map / Code Health** de `main`.
   - Pestaña 2: **CodeScene Community → Change Coupling** (donde se ve `pricing_rules.py` ↔ `invoice_formatter.py`).
   - Pestaña 3: **Repositorio público en GitHub** (para que vean la URL de `git clone` y el `README.md`) + la **PR `demo/refactored`** lista en segundo plano.
4. **Avisa a tus compañeros el día anterior** (si puedes): pedirles traer Python 3, Git y la extensión gratuita `CodeScene` instalada en VS Code les ahorra 3 minutos de arranque.
   - *(Tip)*: Si algún compañero quiere ver también su propio mapa web en CodeScene Community al terminar, basta con que haga un **fork público** del repositorio en GitHub.

---

## 2. Bloque A — Tu explicación inicial (7 minutos exactos)

El objetivo de estos 7 minutos es **enganchar, dar el marco conceptual de CodeScene y dejarles arrancando sin dudas**. No te detengas a explicar el código línea por línea: eso lo descubren ellos en la guía.

| Minuto | Qué proyectas | Qué dices / haces |
| :---: | :--- | :--- |
| **0:00 – 1:30** | Portada / Repo GitHub | **Contexto (90 s)**: *"ShopFlow es una tienda online con 5 meses de historial y 4 desarrolladores. Cada vez cuesta más tocar pedidos sin romper algo. Vamos a usar CodeScene para ver cómo se mide y gestiona la deuda técnica en un proyecto real."* |
| **1:30 – 3:30** | CodeScene Community: **Hotspots & Code Health** | **El factor diferencial de CodeScene (2 min)**: Muestra los 2 archivos en rojo/naranja: `order_processor.py` y `legacy_report_exporter.py`. Lanza la pregunta rápida (15 s): *"Si hoy solo tenéis 40 minutos, ¿cuál arregláis?"* Revela el **Hotspot Map**: `order_processor.py` concentra decenas de commits recientes (deuda con interés altísimo), mientras `legacy_report_exporter.py` lleva **>8 meses congelado** (y escrito por `Carlos Mendez`, un ex-dev → *Knowledge Loss*, pero interés hoy ~0). |
| **3:30 – 4:30** | CodeScene Community: **Change Coupling** | **Acoplamiento oculto (1 min)**: Enseña el enlace fuerte entre `pricing_rules.py` e `invoice_formatter.py`: *"No se importan entre sí, un linter tradicional no vería nada, pero en Git cambian juntos casi el 100% de las veces porque duplican países/IVA."* |
| **4:30 – 6:00** | Tu **VS Code** con `src/order_processor.py` | **Cómo verán mejorar su código en vivo (90 s)**: Enseña la puntuación de **Code Health** en la extensión local de CodeScene y los avisos (*Deep Nested Complexity*, *Brain Method*, *Bumpy Road*, *Excess Arguments*, *Code Duplication*). Ejecuta `python3 -m unittest discover -s tests -v` → **20 OK en 0.002s**: *"Esta es vuestra red de seguridad: refactorizamos siempre con tests en verde."* |
| **6:00 – 7:00** | GitHub / URL del repo en grande | **Instrucciones de arranque (1 min)**: Deja proyectada la URL del repo y diles: *"Clonad el repo, instalad la extensión CodeScene en VS Code y seguid `docs/GUIA_TALLER_ALUMNOS.md` paso a paso. Tenéis 40 minutos: Parte 0-1 diagnóstico, Parte 2 refactorizar el Hotspot en 4 pasos viendo subir el Code Health a verde, y Parte 3 romper el Change Coupling. En la guía hay pistas desplegables si os atascáis, y yo paso por las mesas ayudando."* |

---

## 3. Bloque B — Supervisión durante los 40 minutos (que todo vaya como la seda)

### Qué dejar proyectado en pantalla mientras trabajan
Deja una diapositiva o ventana limpia con solo **4 datos visibles desde el fondo del aula**:
1. **URL del repo**: `git clone https://github.com/<TU_USUARIO>/<TU_REPO>.git`
2. **Extensión VS Code**: `CodeScene` (`CodeScene.codescene`)
3. **Comando de tests**: `python3 -m unittest discover -s tests -v`
4. **Hoja de ruta y tiempos orientativos**:
   - `00–10 min`: Arranque + Diagnóstico (Partes 0 y 1)
   - `10–30 min`: Refactor `order_processor.py` (Parte 2 — Pasos 1 a 4)
   - `30–37 min`: Romper *Change Coupling* (Parte 3)
   - `37–40 min`: Verificación final + Reto Extra (Parte 4)

### Checklist de control por rondas (para pasear por las mesas)

- **Minuto 5 (primera vuelta rápida — evitar cuellos de botella de entorno)**:
  - Comprueba que todos hayan clonado el repo y les salgan `20 tests OK`.
  - Si a alguien le falla la extensión de CodeScene o no tiene VS Code: júntalo en pareja (*pair programming*) o indícale que puede hacer la refactorización guiándose por los tests y comparando al final con la extensión del compañero.
- **Minuto 15 (segunda vuelta — vigilar el Paso 2)**:
  - El **Paso 2** (*Extract Function*) es el más largo. Recuerda en voz alta (10 s) si ves a varios dudando: *"Si os atascáis extrayendo funciones, tenéis pistas desplegables en la guía y el esquema completo en `docs/SOLUCIONES_REFERENCIA.md`."*
  - Avisa cuando pasen al **Paso 3**: recuérdales actualizar los 2 métodos helper (`_run_process_order` y `_run_estimate_quote`) en `tests/test_order_processor.py` para que no se asusten si les fallan los tests al cambiar la firma a `OrderRequest`!
- **Minuto 28–30 (aviso de transición)**:
  - Haz un breve aviso general (15 s): *"Quedan 10 minutos; quienes ya tengáis `order_processor.py` en verde pasad a la Parte 3 para romper el Change Coupling entre `pricing_rules.py` e `invoice_formatter.py`."*
- **Minuto 35 (para grupos muy rápidos)**:
  - Redirígelos al **Reto Extra** al final de `docs/GUIA_TALLER_ALUMNOS.md` (añadir el cupón `BLACKFRIDAY` sobre el código ya limpio y ver cómo se mantiene el *Code Health*) o enséñales en tu portátil la PR `demo/refactored` en CodeScene Community.
- **Minuto 39–40 (cierre relámpago opcional si tienes 1–2 min)**:
  - Pregunta en alto qué puntuación de *Code Health* inicial y final han conseguido (de ~4 a ~9.5–10) y proyecta 30 segundos la **PR `demo/refactored` en GitHub** mostrando el comentario automático de **CodeScene Quality Gate** (*"Así es como esto se automatiza en un equipo real para que la deuda técnica no vuelva a entrar"*).

---

## 4. Problemas frecuentes y solución en 15 segundos

| Problema en el aula | Solución inmediata |
| :--- | :--- |
| `python3` no encontrado (en Windows suele ser `python` o `py`) | Usar `python -m unittest discover -s tests -v` o `py -m unittest discover -s tests -v`. |
| La extensión CodeScene no muestra la nota al abrir el archivo | Guardar el archivo (`Ctrl+S`), esperar 3 segundos o abrir la pestaña **Problems** (`Ctrl+Shift+M`) / panel de CodeScene en la barra lateral. |
| Al pasar al Paso 3 fallan todos los tests de `test_order_processor.py` | Olvidaron actualizar `_run_process_order` y `_run_estimate_quote` en `tests/test_order_processor.py` (son solo 2 líneas). |
| Alguien rompe la lógica de redondeo en el Paso 2 y no encuentra dónde | Que haga `git diff` para ver qué cambió, o consulte la función equivalente en `docs/SOLUCIONES_REFERENCIA.md`. |
| Falla el Wi-Fi en tus 7 minutos iniciales | Usa **capturas de pantalla previas** de CodeScene Community (Hotspots, Change Coupling, Knowledge Loss y PR Check). La práctica de 40 minutos en local funciona **100% offline** una vez clonado el repo (incluso puedes pasar un `.zip` por pendrive si hiciera falta). |
