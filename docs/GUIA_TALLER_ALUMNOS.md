# Guía de la Práctica: Gestión de Deuda Técnica con CodeScene (40 min)

Esta guía está diseñada para que puedas completar la práctica **de forma autónoma en 40 minutos** (individualmente o en parejas).
Avanza paso a paso, guarda tus cambios tras cada bloque, **observa cómo sube el *Code Health* en CodeScene** y ejecuta los tests para confirmar que no has roto nada.

> **Comando clave que ejecutarás tras cada paso:**
> ```bash
> python3 -m unittest discover -s tests -v
> ```

---

## Parte 0 — Puesta a punto y línea base (5 min)

> **Nota sobre CodeScene Community (versión gratuita):**
> Toda esta práctica está diseñada para funcionar **100 % gratis** con la extensión de **CodeScene** en VS Code y el plan **CodeScene Community** (repositorios públicos).
> Si ves algún botón de *AI Refactor / ACE* en la extensión, **ignóralo** (requiere licencia de pago); el objetivo de la práctica es entender y refactorizar cada *code smell* por tu cuenta.

1. Abre la carpeta del repositorio en **VS Code**.
2. Comprueba que tienes instalada la extensión **CodeScene** (`Ctrl+Shift+X` → `CodeScene`). Si te solicita iniciar sesión en alguna versión reciente, puedes usar tu cuenta gratuita de GitHub (**CodeScene Community**).
3. Ejecuta los tests en la terminal integrada:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
   Debes obtener **`20 tests OK`**.
4. Abre estos 4 archivos en VS Code, espera 2–3 segundos a que la extensión calcule el **Code Health** (aparece en la barra/CodeLens y en la pestaña *Problems*, `Ctrl+Shift+M`) y anota sus valores iniciales:

| Archivo | Code Health inicial (1–10) | ¿Tiene muchos cambios recientes en Git? | ¿Prioridad hoy? |
| :--- | :---: | :---: | :---: |
| `src/inventory.py` | | Poco (módulo estable) | Referencia sana |
| `src/legacy_report_exporter.py` | | No (sin cambios en >8 meses) | |
| `src/order_processor.py` | | Muchísimos (Hotspot principal) | |
| `src/invoice_formatter.py` | | Medio (cambia siempre junto a `pricing_rules.py`) | |

*(Opcional)* Si quieres comprobar el historial por tu cuenta desde la terminal:
```bash
git log --pretty=format: --name-only | grep '^src/' | sort | uniq -c | sort -rn
```

---

## Parte 1 — Diagnóstico y priorización (5 min)

Antes de tocar una sola línea de código, responde brevemente (para ti o en pareja):

1. Tanto `src/order_processor.py` como `src/legacy_report_exporter.py` tienen un **Code Health bajo**. ¿Por qué CodeScene prioriza `src/order_processor.py` y nos recomienda **dejar tranquilo** `src/legacy_report_exporter.py`?
2. Abre `src/order_processor.py` y revisa los avisos de CodeScene (*Problems* / *CodeLens*). Identifica cuáles de estos *code smells* te marca:
   - [ ] *Brain Method* / *Large Method* / *Complex Method*
   - [ ] *Bumpy Road Ahead*
   - [ ] *Deep, Nested Complexity*
   - [ ] *Complex Conditional*
   - [ ] *Excess Number of Function Arguments*
   - [ ] *Code Duplication*

> **Regla de oro**: *Deuda técnica en código que nadie toca = tipo de interés ~0.* Nos centramos en el **Hotspot** (`src/order_processor.py`).

---

## Parte 2 — Refactorización guiada de `src/order_processor.py` (20 min)

Anota tu evolución de **Code Health** de `src/order_processor.py` tras cada paso:

| Paso | Code Health (1–10) | Mejora acumulada | Tests |
| :--- | :---: | :---: | :---: |
| Inicio | | — | 20/20 |
| Tras Paso 1 (Guard Clauses y Predicados) | | | 20/20 |
| Tras Paso 2 (Extract Functions) | | | 20/20 |
| Tras Paso 3 (`OrderRequest` Parameter Object) | | | 20/20 |
| Tras Paso 4 (Fin de la duplicación DRY) | | | 20/20 |

---

### Paso 1: Aplanar anidamiento y simplificar condicionales (5 min)

**Objetivo**: eliminar *Deep, Nested Complexity* y *Complex Conditional*.

1. En el **Bloque 1** de `process_order`, sustituye los `if ... else: raise` anidados por **Guard Clauses** (valida primero los casos inválidos y lanza la excepción directamente).
2. Extrae una función auxiliar `_validate_item(item, inventory)` para sacar las validaciones del bucle `for`.
3. Extrae dos funciones de predicado con nombres claros para los condicionales largos:
   - Elegibilidad de descuento por nivel de cliente (`VIP` / `GOLD` / `SILVER`).
   - Condición de revisión antifraude manual (`_requires_manual_fraud_review`).
4. **Guarda, mira CodeScene y ejecuta los tests (`20 OK`).**

<details>
<summary>💡 Ver pista para el Paso 1</summary>

```python
def _validate_item(item: OrderItem, inventory: InventoryService | None) -> None:
    if item.quantity <= 0:
        raise ValueError(f"Cantidad inválida para {item.sku}")
    if item.unit_price < 0:
        raise ValueError(f"Precio negativo en {item.sku}")
    if item.weight_kg < 0:
        raise ValueError(f"Peso negativo en {item.sku}")
    if inventory is not None and not inventory.has_stock(item.sku, item.quantity):
        raise InsufficientStockError(f"Sin stock suficiente para SKU {item.sku}")
```

Y para el condicional de antifraude:
```python
def _requires_manual_fraud_review(
    final_total: float,
    customer_tier: str,
    customer_country: str,
    item_count: int,
    shipping_method: str,
) -> bool:
    high_standard = final_total >= 1500.0 and customer_tier == "STANDARD"
    high_americas = final_total >= 3000.0 and customer_country in ("US", "MX")
    bulky_express = item_count > 15 and shipping_method == "EXPRESS"
    return high_standard or high_americas or bulky_express
```
</details>

---

### Paso 2: Romper el *Brain Method* y el *Bumpy Road* (7 min)

**Objetivo**: eliminar *Brain Method*, *Large Method*, *Complex Method* y *Bumpy Road Ahead*.

Extrae cada responsabilidad de `process_order` en una función pequeña y cohesionada (máximo ~15–25 líneas cada una):
1. `_summarize_items(items, inventory=None)` → valida y devuelve `(subtotal, total_weight, electronics_total)`.
2. `_calculate_discounts(...)` → combina descuento de electrónica, descuento de nivel de cliente, cupones (`_apply_coupon(...)`) y tope del 40%.
3. `_calculate_shipping_cost(...)` → calcula envío (`PICKUP`, `EXPRESS`, `STANDARD`), seguro y tarifa de regalo.
4. `_calculate_loyalty_redemption(gross_total, loyalty_points_used)` y `_calculate_earned_points(discounted_subtotal, customer_tier)`.

Al terminar este paso, `process_order` debe quedar como un **orquestador lineal de ~25–35 líneas**.
**Guarda, mira el salto de *Code Health* en CodeScene y ejecuta los tests (`20 OK`).**

<details>
<summary>💡 Ver pista para el Paso 2</summary>

Si una función extraída te sigue saliendo larga (como el cálculo de envío o de descuentos), divídela un nivel más:
- `_calculate_electronics_discount(electronics_total)`
- `_calculate_tier_discount(...)`
- `_apply_coupon(...)`
- `_calculate_express_shipping(country, total_weight)`
- `_calculate_standard_shipping(country, total_weight)`

Si te atascas en algún detalle, puedes consultar [SOLUCIONES_REFERENCIA.md](SOLUCIONES_REFERENCIA.md).
</details>

---

### Paso 3: Eliminar *Excess Number of Function Arguments* con `OrderRequest` (4 min)

**Objetivo**: eliminar los avisos de demasiados parámetros en `process_order`, `estimate_order_quote` y tus funciones auxiliares.

En `src/models.py` ya tienes listo el `@dataclass` **`OrderRequest`**.

1. Importa `OrderRequest` en `src/order_processor.py`:
   ```python
   from src.models import OrderItem, OrderRequest
   ```
2. Simplifica las firmas públicas y pasa `request` a tus funciones auxiliares (apuntando a ≤ 3–4 parámetros por función):
   ```python
   def process_order(request: OrderRequest, inventory: InventoryService) -> dict:
   def estimate_order_quote(request: OrderRequest) -> dict:
   ```
3. Abre `tests/test_order_processor.py` y actualiza **solo los dos métodos helper** al principio de `TestOrderProcessor`:
   ```python
   def _run_process_order(self, request: OrderRequest, inventory: InventoryService) -> dict:
       return process_order(request, inventory)

   def _run_estimate_quote(self, request: OrderRequest) -> dict:
       return estimate_order_quote(request)
   ```
4. **Guarda, comprueba CodeScene y ejecuta los tests (`20 OK`).**

---

### Paso 4: Eliminar *Code Duplication* en `estimate_order_quote` (4 min)

**Objetivo**: eliminar la lógica copiada y pegada entre `process_order` y `estimate_order_quote` (*DRY*).

1. Reemplaza el cuerpo gigante de `estimate_order_quote(request)` reutilizando directamente las funciones que creaste en el Paso 2 (`_summarize_items(..., inventory=None)`, `_calculate_discounts(...)`, `_calculate_shipping_cost(...)` y `calculate_tax(...)`).
2. `estimate_order_quote` debería quedarse en **~15 líneas**.
3. **Guarda, ejecuta los tests (`20 OK`) y anota tu *Code Health* final**: ¡deberías estar en **zona verde (~9.5 – 10.0)**!

<details>
<summary>💡 Ver pista para el Paso 4</summary>

```python
def estimate_order_quote(request: OrderRequest) -> dict:
    summary = _summarize_items(request.items, inventory=None)
    discount, free_shipping, _ = _calculate_discounts(request, summary)
    discounted_subtotal = round(summary.subtotal - discount, 2)
    shipping_cost = _calculate_shipping_cost(
        request, summary.total_weight, discounted_subtotal, free_shipping
    )
    tax = calculate_tax(discounted_subtotal + shipping_cost, request.customer_country)
    total = round(discounted_subtotal + shipping_cost + tax, 2)

    return {
        "country": request.customer_country.upper(),
        "currency": get_currency(request.customer_country),
        "subtotal": round(summary.subtotal, 2),
        "discount": discount,
        "shipping_cost": shipping_cost,
        "tax": tax,
        "total": total,
    }
```
</details>

---

## Parte 3 — Romper el *Change Coupling* (7 min)

En el análisis de CodeScene Community vimos que `src/pricing_rules.py` y `src/invoice_formatter.py` tienen un **acoplamiento temporal cercano al 100%**: cada vez que la empresa entra en un nuevo país, hay que editar **ambos archivos** porque cada uno guarda sus propias tablas de impuestos y monedas.

1. Abre `src/pricing_rules.py` y crea una única fuente de verdad usando un `@dataclass`:
   - `CountryTaxConfig(tax_rate, tax_label, currency_code, currency_symbol)`
   - Un único diccionario `COUNTRY_CONFIGS: dict[str, CountryTaxConfig]`
   - Añade y exporta `get_tax_label(country: str) -> str` y `get_currency_symbol(country: str) -> str` (manteniendo `get_tax_rate`, `get_currency` y `calculate_tax` funcionando igual).
2. Abre `src/invoice_formatter.py`, elimina `COUNTRY_TAX_LABELS` y `COUNTRY_CURRENCY_SYMBOLS`, e importa `get_tax_label` y `get_currency_symbol` desde `src.pricing_rules`.
3. Ejecuta los tests (`20 OK`).
4. **Prueba de fuego del desacoplamiento**: añade Países Bajos (`"NL"`, `0.21`, `"BTW (21%)"`, `"EUR"`, `"€"`) tocando **ÚNICAMENTE `src/pricing_rules.py`**. Comprueba que `format_invoice({"order_id": "ORD-NL", "customer_name": "Jan", "country": "NL", "subtotal": 100.0, "discount": 0.0, "shipping_cost": 0.0, "tax": 21.0, "total": 121.0})` ya muestra `BTW (21%): 21.00 €` **sin haber tocado `src/invoice_formatter.py`**!

<details>
<summary>💡 Ver pista para la Parte 3</summary>

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class CountryTaxConfig:
    tax_rate: float
    tax_label: str
    currency_code: str
    currency_symbol: str

COUNTRY_CONFIGS: dict[str, CountryTaxConfig] = {
    "ES": CountryTaxConfig(0.21, "IVA (21%)", "EUR", "€"),
    "PT": CountryTaxConfig(0.23, "IVA (23%)", "EUR", "€"),
    "FR": CountryTaxConfig(0.20, "TVA (20%)", "EUR", "€"),
    "DE": CountryTaxConfig(0.19, "MwSt (19%)", "EUR", "€"),
    "IT": CountryTaxConfig(0.22, "IVA (22%)", "EUR", "€"),
    "UK": CountryTaxConfig(0.20, "VAT (20%)", "GBP", "£"),
    "US": CountryTaxConfig(0.08, "Sales Tax (8%)", "USD", "$"),
    "MX": CountryTaxConfig(0.16, "IVA (16%)", "MXN", "MX$"),
}
```
</details>

---

## Parte 4 — Verificación final y reflexión (3 min)

1. Ejecuta la suite completa de tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
2. Comprueba en VS Code que `src/order_processor.py`, `src/pricing_rules.py` y `src/invoice_formatter.py` están todos en **verde (~9.5 – 10.0)** en CodeScene.
3. *(Opcional — si trabajaste sobre un fork público en GitHub)* Haz `git commit` y `git push` a tu fork público, entra en tu proyecto gratuito de **CodeScene Community** (`codescene.io`) y pulsa **Run Analysis** para ver cómo `src/order_processor.py` pasa de rojo a verde en el mapa web de *Hotspots*.
4. *(Opcional)* Si quieres comparar tu refactorización con la solución de referencia:
   ```bash
   git diff demo/refactored -- src/order_processor.py
   ```
5. **Cierre reflexivo**:
   - ¿Cuántos puntos de *Code Health* has recuperado en `src/order_processor.py`?
   - ¿Qué paso produjo el mayor salto en la puntuación?
   - ¿Por qué crees que los tests unitarios fueron imprescindibles durante los 40 minutos?

---

## Reto Extra (si terminas antes de los 40 min)

Comprueba en persona el **beneficio real** de pagar deuda técnica:
1. Añade un nuevo cupón promocional `"BLACKFRIDAY"` (25% de descuento para pedidos con subtotal ≥ 100€) en `src/order_processor.py`.
2. Escribe un test unitario en `tests/test_order_processor.py` que lo verifique tanto en `process_order` como en `estimate_order_quote`.
3. Fíjate en dos cosas:
   - Gracias a eliminar la duplicación (Paso 4), **solo has tenido que añadir la regla en UN sitio** (`_apply_coupon`) y funciona automáticamente en ambos flujos.
   - Revisa en CodeScene que tu nuevo código **no degrada el *Code Health*** (manteniéndote en verde).
