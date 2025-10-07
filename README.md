# ShopFlow — Práctica de Gestión de Deuda Técnica con CodeScene

Práctica guiada de **40 minutos** para la asignatura **Evolución del Software**.

Tu objetivo es **medir, priorizar y reducir la deuda técnica** de un proyecto Python real (*ShopFlow*) usando **CodeScene**, comprobando en tiempo real cómo sube el **Code Health** de tu código mientras mantienes la batería de tests siempre en verde.

---

## Arranque en 2 minutos

### 1. Requisitos (100 % gratuito con CodeScene Community)
- **Python 3.10+** (sin `pip install`; usa `unittest` de la librería estándar).
- **VS Code** con la extensión gratuita **CodeScene** (`CodeScene.codescene`):
  - Abre Extensiones (`Ctrl+Shift+X`) → busca **`CodeScene`** → **Instalar**.
  - El análisis local de **Code Health** es gratuito (ignora funciones de pago como *ACE / AI Auto-Refactor*; en esta práctica refactorizamos a mano para entender cada *smell*).
- *(Opcional)* Cuenta gratuita en **CodeScene Community** (`codescene.io`, login con GitHub) si haces **fork público** y quieres ver la evolución en el dashboard web.

### 2. Clona y comprueba los tests
```bash
git clone https://github.com/anlime10/Shopflow-Codescene-Taller.git
cd Shopflow-Codescene-Taller
python3 -m unittest discover -s tests -v
```
Deberías ver **`Ran 20 tests ... OK`**.

---

## ¿Qué hago ahora?

👉 **Abre y sigue paso a paso la guía de la práctica: [docs/GUIA_TALLER_ALUMNOS.md](docs/GUIA_TALLER_ALUMNOS.md)**

---

## Mapa rápido del proyecto

| Archivo | Rol en la práctica |
| :--- | :--- |
| `src/order_processor.py` | **Hotspot crítico** (bajo *Code Health* + decenas de cambios recientes). **Objetivo principal (Parte 2).** |
| `src/legacy_report_exporter.py` | **Deuda congelada** (bajo *Code Health*, pero sin cambios en >8 meses). **No refactorizar.** |
| `src/pricing_rules.py` y `src/invoice_formatter.py` | **Change Coupling** (cambian juntos en Git al duplicar reglas por país). **Objetivo Parte 3.** |
| `src/inventory.py`, `src/models.py` y módulos auxiliares | **Código sano de referencia** (*Code Health* ~10/10). Incluye `OrderRequest` para el Paso 3. |
| `tests/` | Red de seguridad con 20 tests unitarios. |

---

## Otros documentos

- **Guía paso a paso para realizar la práctica (40 min)**: [docs/GUIA_TALLER_ALUMNOS.md](docs/GUIA_TALLER_ALUMNOS.md)
- **Soluciones de referencia** *(consultar solo si te atascas o al terminar)*: [docs/SOLUCIONES_REFERENCIA.md](docs/SOLUCIONES_REFERENCIA.md)
- **Guión del ponente (explicación de 7 min + seguimiento)**: [docs/GUION_PONENTE.md](docs/GUION_PONENTE.md)
