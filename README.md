[README.md](https://github.com/user-attachments/files/37022407/README.md)
# Control del Taller de Talavera

App web para llevar el control de un negocio de talavera: **inventario de piezas, ventas en tienda, pedidos con anticipo y cuentas del día**. Sustituye las libretas donde se anotaban pedidos y cuentas.

- **Stack:** Python · Streamlit · PostgreSQL (Neon) · pandas · Plotly
- **Origen:** adaptada de la app de inventario interno de Fisioser (misma arquitectura).
- **Usuarios:** la dueña y su personal usan la app; la base de datos la administra el desarrollador.

---

## Contenido

1. [Funciones](#1-funciones)
2. [Estructura del proyecto](#2-estructura-del-proyecto)
3. [Instalación y ejecución local](#3-instalación-y-ejecución-local)
4. [Variables de entorno](#4-variables-de-entorno)
5. [Base de datos (Neon)](#5-base-de-datos-neon)
6. [Modelo de datos](#6-modelo-de-datos)
7. [Reglas de negocio](#7-reglas-de-negocio)
8. [Seguridad](#8-seguridad)
9. [Respaldos](#9-respaldos)
10. [Organización del código](#10-organización-del-código)
11. [Cómo hacer cambios](#11-cómo-hacer-cambios)
12. [Limitaciones y pendientes](#12-limitaciones-y-pendientes)
13. [Historial de cambios](#13-historial-de-cambios)

---

## 1. Funciones

La app tiene 6 pestañas, más la barra lateral.

| Pestaña | Qué hace |
|---|---|
| **📊 Resumen** | Lo que entró hoy; ingresos, gastos y balance del mes; pedidos activos, entregas de los próximos 7 días y atrasadas; saldo por cobrar; piezas por acabarse; lo más vendido en 30 días; gráfica de ingresos y gastos de 14 días; valor del inventario. |
| **🔎 Buscar** | Buscador de piezas por nombre (o parte), diseño, medida o categoría, sin importar mayúsculas ni acentos; con varias palabras exige todas. Muestra la ficha de cada pieza: categoría, medida, diseño, estado (disponible / por acabarse / agotada / inactiva), existencias, piezas en pedidos por entregar, libres para vender, vendidas en 30 días, precios, costo y ganancia por pieza, últimas fechas de venta y entrada, pedidos que la llevan y últimos movimientos. |
| **🛒 Vender** | Venta de mostrador con varias piezas. Usa el precio de lista (o el de mayoreo) si no se captura otro. Descuenta el inventario y registra el ingreso en caja, todo en una transacción. |
| **📋 Pedidos** | Alta de pedidos con piezas del catálogo o personalizadas, anticipo, fecha de entrega y quién atendió. Lista de activos con la etapa en que va cada pedido y alertas; cobro de abonos; **seguimiento** (estado, responsable y compromiso del taller, quién registra cada paso); **historial con fecha, hora y quién** de todo lo que pasó, y tiempo en cada etapa; modificación del pedido; descuento de inventario al entregar; historial general. Botones de WhatsApp para avisar al cliente y para compartir el pedido con el equipo. |
| **🏺 Inventario** | Alta de piezas, entradas (producción o compra, con costo promedio), mermas (piezas quebradas), corrección por conteo físico, edición y desactivación, catálogo con filtros y bitácora de movimientos. |
| **💰 Cuentas** | Registro de gastos y otros ingresos, corte del día (con el efectivo neto por forma de pago), borrado de movimientos equivocados, resumen mensual por categoría con tendencia de 6 meses |
| **Barra lateral** | Logo, interruptor **Ocultar cifras**, **respaldo en Excel** y cerrar sesión. |

### Seguimiento de pedidos (taller ↔ tienda)

Está pensado para que no haya "yo te dije" contra "a mí no me avisaron", y para detectar tiempos muertos.

| Estado | Significa |
|---|---|
| Pendiente | Registrado en tienda; falta mandarlo al taller. |
| En producción | Ya está en el taller. **Obligatorio:** quién lo recibió allá y para cuándo se comprometió a terminarlo. |
| Terminado en taller | El taller lo terminó; falta traerlo a la tienda. |
| Listo para entregar | Ya está en la tienda. |
| Entregado / Cancelado | Cierre. |

- **Cada acción pide el nombre de quien la hace** y queda en el historial con fecha y hora: registro (*Atendió*), cambios de estado, modificaciones (con el detalle de qué cambió), pagos (*Recibió*), pagos borrados, notas y cambios en el compromiso del taller. La app recuerda el último nombre usado en la sesión.
- **Tiempo en cada etapa:** se calcula con el historial (por ejemplo, *Pendiente 1 d 6 h · En producción 8 d · Terminado en taller 3 d ⚠️ tiempo muerto*).
- **Alertas** (en Resumen, Activos y el detalle del pedido):
  - 🟠 pendiente sin mandar al taller más de `DIAS_ALERTA_PENDIENTE` días (1);
  - 🔴 taller atrasado (pasó su fecha de compromiso);
  - 🟠 terminado sin traer a la tienda más de `DIAS_ALERTA_TERMINADO` días (1).
- El **mensaje al equipo** por WhatsApp incluye el responsable del taller y su fecha de compromiso, así el compromiso también queda por escrito en el grupo.

**En toda la app:**
- Casi todos los campos tienen un **texto de ayuda** (ícono **?**) que explica qué poner.
- Las capturas tienen botón para **cancelar o descartar**:
  - *Vender* → **Cancelar venta** (limpia la captura sin registrar nada).
  - *Nuevo pedido* → **Cancelar pedido** (limpia la captura sin guardar nada).
  - *Modificar pedido* → **Descartar cambios** (deja el pedido como estaba).
- Un pedido **ya guardado** que el cliente ya no quiere se cancela cambiando su estado a **Cancelado**. Queda en el historial y deja de contar como pendiente y por cobrar.

### WhatsApp

La app **no manda mensajes por su cuenta** ni usa la API de WhatsApp Business. Genera enlaces `wa.me` que abren el WhatsApp de la persona con el texto ya escrito, y ella decide si lo envía. Funciona con WhatsApp normal y sin configurar nada.

- **Al cliente:** enlace `wa.me/<número>?text=...`. Si el teléfono tiene 10 dígitos, se le antepone `52` (México).
- **Al equipo:** enlace `wa.me/?text=...`, que abre WhatsApp para elegir el grupo. Por defecto el mensaje va **sin precios**; una casilla permite incluirlos.

---

## 2. Estructura del proyecto

```
talavera_app.py     # toda la app (una sola página de Streamlit)
requirements.txt    # dependencias
esquema.sql         # estructura completa de la base + SQL del usuario limitado (referencia)
migraciones/        # cambios de estructura para bases que ya existen, en orden
    002_seguimiento_pedidos.sql
static/
    logo.jpg        # logo de la tienda (acepta .jpg, .jpeg, .png o .webp)
README.md
```

La carpeta `static/` se busca **junto a `talavera_app.py`**, sin importar desde dónde se ejecute la app. Si no hay logo, la app funciona igual.

---

## 3. Instalación y ejecución local

Requiere Python 3.9 o superior (usa `zoneinfo`).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export DATABASE_URL="postgresql://usuario:contraseña@host/neondb?sslmode=require"
export ADMIN_PASSWORD="una frase larga de acceso"
streamlit run talavera_app.py
```

Dependencias (`requirements.txt`): `streamlit>=1.37`, `psycopg2-binary`, `pandas`, `plotly`, `openpyxl` (este último para el respaldo en Excel).

> **Nota:** las versiones nuevas de Streamlit pueden mostrar avisos de que `use_container_width` está en desuso. Son solo avisos; la app funciona igual.

### Despliegue

Igual que la app de Fisioser: se sube el repositorio al servicio de hosting y las variables de entorno se configuran como *secrets* del servicio. **Nunca** se suben al repositorio la cadena de Neon ni la contraseña. Si se usa `.env` o `.streamlit/secrets.toml`, deben estar en `.gitignore`.

---

## 4. Variables de entorno

| Variable | Obligatoria | Por defecto | Descripción |
|---|---|---|---|
| `DATABASE_URL` | ✅ | — | Cadena de conexión de PostgreSQL. En producción, con el usuario limitado `app_talavera` (ver §5). |
| `ADMIN_PASSWORD` | ✅ | — | Contraseña única de acceso a la app. |
| `NEGOCIO_NAME` | | `Talavera` | Nombre que aparece en el login, el título y los mensajes de WhatsApp. |
| `PRIMARY_COLOR` | | `#2869a1` | Color principal (botones, títulos, pestañas). |
| `ZONA_HORARIA` | | `America/Mexico_City` | Zona que define qué es "hoy". Importa porque el servidor suele estar en UTC. |
| `SESION_MINUTOS` | | `30` | Minutos de inactividad antes de cerrar la sesión. |

Si falta `DATABASE_URL` o `ADMIN_PASSWORD`, la app se detiene con un mensaje de error.

---

## 5. Base de datos (Neon)

### Quién hace qué

- **Desarrollador:** guarda las credenciales del dueño (`neondb_owner`) y es el único que cambia la estructura de la base (tablas y columnas).
- **App:** se conecta con `app_talavera`, que solo puede leer, insertar, actualizar y borrar registros.

### Primera instalación

1. Crear el proyecto y la base en Neon.
2. Crear las tablas por cualquiera de estos dos caminos:
   - correr `esquema.sql` en el **SQL Editor** de Neon con el usuario dueño, **o**
   - abrir la app una vez con la cadena del dueño (`init_db()` crea lo que falte).
3. Crear el usuario limitado con el bloque comentado al final de `esquema.sql`:

```sql
CREATE ROLE app_talavera WITH LOGIN PASSWORD 'una-frase-larga-y-propia';
GRANT CONNECT ON DATABASE neondb TO app_talavera;
GRANT USAGE ON SCHEMA public TO app_talavera;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_talavera;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_talavera;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_talavera;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO app_talavera;
```

4. Cambiar `DATABASE_URL` de la app para que use `app_talavera`. El host y el `?sslmode=require` se quedan igual.

**Notas:**
- Crear el rol **con SQL**, no desde la sección *Roles* del panel de Neon: los roles creados desde el panel reciben permisos amplios.
- Neon puede rechazar contraseñas cortas o débiles.
- `init_db()` primero revisa si las 5 tablas existen y, si ya están, no ejecuta `CREATE`. Por eso la app arranca con el usuario limitado, que no tiene permiso para crear tablas.
- En el plan gratuito, Neon suspende la base cuando no se usa. La primera carga del día puede tardar unos segundos.

---

## 6. Modelo de datos

```
productos 1───* movimientos_inventario *───1 caja
    │                                          │
    └───* pedido_detalle *───1 pedidos 1───*───┘
```

Todos los importes son `NUMERIC(12,2)`. En la app se convierten a `float` para mostrarlos.

### `productos`: catálogo e inventario

| Columna | Tipo | Notas |
|---|---|---|
| `id` | SERIAL PK | |
| `nombre` | VARCHAR(255) UNIQUE | Nombre visible; también se usa para elegir la pieza en ventas y pedidos. |
| `categoria` | VARCHAR(60) | Lista `CATEGORIAS` del código. |
| `medida`, `diseno` | VARCHAR | Texto libre. |
| `existencias` | INTEGER | Piezas disponibles. Solo cambia por movimientos (entrada, venta, merma, ajuste, pedido). |
| `stock_minimo` | INTEGER | Si `existencias <= stock_minimo`, la pieza aparece como "por acabarse". |
| `costo` | NUMERIC | Costo promedio ponderado por pieza. |
| `precio_venta`, `precio_mayoreo` | NUMERIC | Si el mayoreo está en 0, se usa el precio normal. |
| `activo` | BOOLEAN | Las piezas inactivas no aparecen para vender ni en pedidos, pero conservan su historial. |

### `movimientos_inventario`: bitácora de piezas

| Columna | Notas |
|---|---|
| `producto_id` | FK → productos, `ON DELETE SET NULL`. Se conserva `nombre_producto` como texto. |
| `tipo` | `ENTRADA`, `VENTA`, `PEDIDO`, `MERMA`, `AJUSTE` |
| `cantidad` | Siempre positiva, excepto en `AJUSTE`, que guarda la diferencia con signo. |
| `costo_unitario`, `precio_unitario` | Se guardan al momento del movimiento; con ellos se calcula la ganancia por pieza vendida. |
| `caja_id` | FK → caja, `ON DELETE SET NULL`. Liga cada `VENTA` con su cobro. |
| `fecha` | Fecha de la operación (la que captura el usuario). `registrado` es la fecha y hora del sistema. |

### `pedidos`

| Columna | Notas |
|---|---|
| `cliente`, `telefono` | El teléfono es opcional; se usa para los enlaces de WhatsApp. |
| `fecha_pedido`, `fecha_entrega` | La fecha de entrega puede ser nula. |
| `estado` | `Pendiente`, `En producción`, `Listo para entregar`, `Entregado`, `Cancelado` |
| `total` | Suma de las líneas al crear el pedido. |
| `inventario_descontado` | Evita descontar dos veces las piezas de catálogo. |

El **folio** que se muestra es el `id` con 4 dígitos (`#0012`). **Lo pagado y el saldo no se guardan**: se calculan en `SQL_PEDIDOS` sumando los `INGRESO` de `caja` ligados al pedido. Así, borrar un pago en caja corrige el saldo solo.

**Seguimiento** (migración 002): `responsable_taller` (quién lo recibió en el taller) y `fecha_compromiso_taller` (para cuándo se comprometió). `SQL_PEDIDOS` calcula además `desde_estado`: el momento del último cambio al estado actual, o `creado` si el pedido es anterior al historial.

### `pedido_eventos`: historial de cada pedido

| Columna | Notas |
|---|---|
| `pedido_id` | FK → pedidos, `ON DELETE CASCADE`. |
| `momento` | Fecha y hora **local** (la pone la app con `ahora()`). |
| `evento` | `Pedido registrado`, `Enviado al taller`, `Terminado en taller`, `Llegó a la tienda`, `Entregado al cliente`, `Pedido cancelado`, `Regresó a pendiente`, `Cambio en el compromiso del taller`, `Pedido modificado`, `Pago recibido`, `Pago borrado`, `Nota`. |
| `estado` | Solo en los eventos que cambian el estado; con estos se calculan los tiempos por etapa. |
| `quien`, `nota` | Quién lo hizo y el detalle. |

### `pedido_detalle`

Líneas del pedido. `producto_id` es nulo en las piezas personalizadas. `ON DELETE CASCADE` desde `pedidos`.

### `caja`: todo el dinero que entra y sale

| Columna | Notas |
|---|---|
| `tipo` | `INGRESO` o `GASTO` |
| `categoria` | Ingresos automáticos: `Venta mostrador`, `Anticipo de pedido`, `Abono / liquidación de pedido`. Ingresos manuales: `Venta sin inventario`, `Otro ingreso`. Gastos: lista `CATEGORIAS_GASTO`. |
| `metodo` | `Efectivo`, `Transferencia`, `Tarjeta` |
| `pedido_id` | FK → pedidos, `ON DELETE SET NULL`. Se llena en anticipos y abonos. |

Índices: `caja(fecha)`, `caja(pedido_id)` y `movimientos_inventario(fecha)`.


---

## 7. Reglas de negocio

Cada operación que toca dinero o inventario corre en **una sola transacción** (`transaccion()`): si algo falla, se revierte todo. Las existencias se leen con `SELECT ... FOR UPDATE` (`_bloquear_producto`) para que dos ventas al mismo tiempo no vendan la misma pieza.

| Operación | Función | Efecto |
|---|---|---|
| Alta de pieza | `crear_producto` | Inserta la pieza; si trae existencias, registra una `ENTRADA` con la nota "Inventario inicial". |
| Entrada | `entrada_producto` | Suma existencias y recalcula el costo: `(exist × costo + cant × costo_nuevo) / (exist + cant)`. Si el costo capturado es 0, conserva el anterior. |
| Merma | `merma_producto` | Resta piezas quebradas. Falla si hay menos de las que se quieren restar. |
| Conteo físico | `corregir_conteo` | Fija las existencias al número contado y registra un `AJUSTE` con la diferencia. |
| Venta | `registrar_venta` | Crea **un** ingreso en caja y un movimiento `VENTA` por línea, ligado con `caja_id`. Falla toda la venta si una pieza no alcanza. |
| Pedido nuevo | `crear_pedido` | Inserta el pedido y su detalle; si hay anticipo, lo registra en caja con `pedido_id`. **No** descuenta inventario. |
| Abono | `registrar_abono` | Ingreso en caja ligado al pedido. |
| Cambio de estado | `cambiar_estado_pedido` | Si pasa a `Entregado` y se pidió descontar, resta las piezas **de catálogo** (las personalizadas no) y marca `inventario_descontado`. Falla si no alcanzan. |
| Cambio de estado (seguimiento) | `cambiar_estado_pedido` | Para «En producción» exige responsable y fecha de compromiso del taller. Anota el evento con quién y nota; si solo cambia el compromiso, anota «Cambio en el compromiso del taller»; si solo hay nota, anota «Nota». Guardar sin cambios no anota nada. |
| Modificar pedido | `editar_pedido` | Cambia cliente, teléfono, fecha de entrega y notas. Si se pasan líneas, reemplaza las piezas y recalcula el total; el saldo se ajusta solo. No permite cambiar piezas si el inventario ya se descontó. |
| Borrar movimiento de caja | `eliminar_caja` | Si era una venta, **regresa las piezas** al inventario y borra sus movimientos. Si era un pago de pedido, el saldo vuelve a subir. |

### Captura de piezas (`armar_lineas`)

Las tablas editables de Vender y Nuevo pedido se convierten en líneas:

- Si el precio está vacío, se usa el precio de lista (o el de mayoreo, si está activado y es mayor a 0).
- Una pieza personalizada necesita descripción.
- Las líneas sin precio o con cantidad inválida generan avisos. En **Vender**, cualquier aviso desactiva el botón de registrar.

### Cálculos del resumen

- **Balance del mes** = ingresos − gastos del mes en `caja`.
- **Ganancia en piezas vendidas** = Σ `(precio_unitario − costo_unitario) × cantidad` de los movimientos `VENTA` y `PEDIDO` del mes. Es confiable solo si el costo de las piezas está capturado.
- **Por cobrar** = suma de los saldos positivos de los pedidos no cancelados.
- **Efectivo neto del día** = ingresos en efectivo − gastos en efectivo de esa fecha.

---

## 8. Seguridad

| Medida | Detalle |
|---|---|
| Inyección SQL | Todas las consultas usan parámetros (`%s`). `cargar_pedidos(condicion)` concatena texto, pero solo recibe condiciones fijas escritas en el código. |
| Contraseña | En variable de entorno; se compara con `hmac.compare_digest`. |
| Sesión | Se cierra tras `SESION_MINUTOS` minutos de inactividad. Al recargar la página hay que volver a entrar. |
| Límite de intentos | 5 fallos seguidos desde el mismo cliente bloquean 5 min; luego 10, 20, 40… hasta 60. Cada fallo espera 1 s. Si hay 25 fallos en total en 15 min, el acceso se pausa para todos. |
| Datos en pantalla | El texto capturado (clientes, notas) nunca se muestra como HTML. |
| Base de datos | Conexión cifrada (`sslmode=require`) y usuario limitado sin permisos de estructura. Probado: `DROP TABLE` con `app_talavera` da "permiso denegado". |

**Detalles del límite de intentos:**
- Los contadores viven en memoria (`st.cache_resource`) y se reinician cuando la app se reinicia.
- El cliente se identifica con el encabezado `X-Forwarded-For` (o `X-Real-Ip`) que pone el hosting. Si no existe, todos cuentan como el mismo cliente.
- El límite general puede dejar a los usuarios legítimos sin acceso durante 15 minutos si alguien lo provoca a propósito. Se ajusta con `LIMITE_GLOBAL`.

**Riesgos conocidos:**
- Hay **una sola contraseña** para todos: no se sabe quién hizo cada operación y cualquiera puede borrar.
- El usuario limitado **sí puede borrar registros** (la app lo necesita); contra eso están los respaldos.
- Se guardan nombres y teléfonos de clientes (datos personales): hay que cuidar el acceso.

---

## 9. Respaldos

- **Desde la app:** barra lateral → *Preparar respaldo* → *Descargar Excel*. Genera `respaldo_talavera_AAAA-MM-DD_HHMM.xlsx` con 6 hojas: Piezas, Pedidos (con pagado, saldo y datos del taller), Detalle de pedidos, Caja, Historial de pedidos y Movimientos de piezas. Conviene descargarlo cada semana.
- **Neon:** permite restaurar a un punto anterior, con una ventana limitada según el plan (revísala en el panel).
- **Respaldo completo (opcional):** `pg_dump "$DATABASE_URL_DUEÑO" > respaldo.sql`

---

## 10. Organización del código

`talavera_app.py` está dividido en secciones numeradas:

| Sección | Contenido |
|---|---|
| 1. Configuración | Variables de entorno, colores, listas de categorías, métodos de pago y estados; CSS. |
| 2. Utilidades | Fechas en la zona configurada, formato de dinero, folios, avisos que sobreviven a `st.rerun()` (`avisar` y `mostrar_aviso`), enlaces y mensajes de WhatsApp. |
| 3. Base de datos | Conexión, `transaccion()`, `consultar`, `consultar_df`, `valor`, `ESQUEMA`, `init_db()`, `SQL_PEDIDOS`. |
| 4. Operaciones del negocio | Funciones de §7. Lanzan `ValueError` con mensajes para el usuario. |
| 5. Captura de piezas | `tabla_vacia`, `armar_lineas`, `resumen_lineas`. |
| 5b. Seguridad | Límite de intentos de acceso. |
| 5c. Respaldo | `HOJAS_RESPALDO`, `generar_respaldo()`. |
| 6. Acceso | Estado de sesión, inactividad, logo, pantalla de login. |
| 7. Barra lateral y pestañas | Interfaz de cada pestaña. |

**Convenciones:**
- Los formularios que deben limpiarse después de guardar usan claves con una versión (`venta_version`, `pedido_version`) que se incrementa al guardar.
- Los mensajes de éxito se guardan con `avisar()` antes de `st.rerun()` y se muestran arriba en la siguiente carga.
- Las fechas de "hoy" se calculan siempre con `hoy()`, nunca con `date.today()`.

---

## 11. Cómo hacer cambios

### Solo interfaz (textos, botones, cálculos)

Basta con publicar la nueva versión de `talavera_app.py`.

### Listas de opciones

Las categorías de piezas, los gastos, las formas de pago y los estados son listas al inicio del código (`CATEGORIAS`, `CATEGORIAS_GASTO`, `METODOS_PAGO`, `ESTADOS_PEDIDO`). Agregar opciones no requiere tocar la base. **Renombrar o quitar** una opción no cambia los registros viejos, que conservan el texto anterior.

### Cambios de estructura (tablas o columnas nuevas)

1. Escribir el SQL del cambio en `migraciones/NNN_descripcion.sql` (número consecutivo) y probarlo, idealmente en una *branch* de Neon. Que sea seguro correrlo dos veces (`IF NOT EXISTS`).
2. Correrlo en el SQL Editor de Neon con el **usuario dueño**, **antes** de publicar la nueva versión de la app.
3. Si es una tabla nueva, los `ALTER DEFAULT PRIVILEGES` le dan permisos a `app_talavera` automáticamente. Si no, hay que darle `GRANT` a mano.
4. Actualizar `ESQUEMA` en el código y `esquema.sql`.
5. Publicar la nueva versión de la app.

> Si se agrega una tabla nueva a `ESQUEMA`, hay que sumarla también a la lista `TABLAS`, que `init_db()` usa para saber si ya existe todo.
>
> Si se publica la app antes de correr la migración, la app **no se cae**: se detiene con un aviso que dice qué tabla falta y que hay que correr el SQL con el usuario dueño.

### Pruebas

Antes de publicar algo que toque dinero o inventario, conviene probarlo contra una base de prueba (una branch de Neon o un PostgreSQL local). La versión actual se probó contra PostgreSQL 16:

- ventas, incluyendo el rechazo cuando no alcanzan las piezas y la reversión completa;
- costo promedio, anticipos, abonos, saldos y descuento único al entregar;
- mermas, ajustes y borrado de ventas con devolución de piezas;
- respaldo en Excel y límite de intentos;
- usuario limitado: puede operar y no puede borrar tablas.

---

## 12. Limitaciones y pendientes

- No hay usuarios separados ni roles (por ejemplo, dueña y ayudante).
- El inventario es de un solo lugar. **Pendiente de confirmar con la dueña:** el negocio tiene tienda y taller por separado; falta decidir si se necesita inventario por ubicación, control de etapas de producción (crudo, bizcocho, esmaltado), gastos por lugar o cajas separadas.
- No se calcula el costo por quema del horno eléctrico; la luz se registra como gasto ("Luz (recibo CFE)"). Se pospuso a petición del negocio.
- Cancelar un pedido no devuelve el anticipo automáticamente: la devolución se registra como gasto "Devolución a cliente".
- Las pantallas aún no se han probado con usuarios reales; esta versión es para revisión con la dueña.

---

## 13. Historial de cambios

**v1.3 (diciembre 2026), archivo `talavera_app_V4.py`**
- Seguimiento de pedidos: estado nuevo **«Terminado en taller»**; responsable y fecha de compromiso del taller; historial con fecha, hora y quién; tiempo en cada etapa; alertas de pedidos atorados en Resumen, Activos y el detalle.
- Campos de nombre: *Atendió* (nuevo pedido), *¿Quién registra este cambio?* (estado), *¿Quién hace el cambio?* (modificar), *Recibió* (pagos).
- El mensaje al equipo incluye el responsable y la fecha del taller.
- Respaldo: hoja nueva «Historial de pedidos».
- Corrección: cada conexión fija la zona horaria (`SET TIME ZONE`), así las horas que pone la base (por ejemplo, la «Hora» del corte de caja) salen en hora de México y no en UTC. Los registros anteriores conservan la hora con la que se guardaron.
- **Requiere correr `migraciones/002_seguimiento_pedidos.sql`** antes de publicar.

**v1.2 (noviembre 2026)**
- Nueva pestaña **🔎 Buscar** (`buscar_piezas`, `ficha_pieza`). La búsqueda se hace en SQL con `translate()` para ignorar acentos (no requiere la extensión `unaccent`), escapa `%` y `_`, y muestra hasta 20 resultados, con la coincidencia exacta primero.
- «En pedidos por entregar» suma las piezas de catálogo de los pedidos que no están entregados ni cancelados y que no han descontado inventario.
- Sin cambios en la base de datos.

**v1.1 (noviembre 2026)**
- Modificar pedido: datos del cliente, fecha de entrega, notas y piezas (recalcula total y saldo; no deja cambiar piezas si ya se descontaron del inventario).
- Botones de cancelar en Vender y Nuevo pedido, y de descartar cambios en Modificar pedido.
- Textos de ayuda en los campos de captura.
- `init_db()` avisa qué tabla falta si el usuario limitado no puede crearla.
- Sin cambios en la base de datos: no hay que correr nada en Neon.

**v1.0 (noviembre 2026), versión para revisión**
- Adaptación de la app de inventario de Fisioser al negocio de talavera.
- Pestañas: Resumen, Vender, Pedidos, Inventario y Cuentas.
- Pedidos con anticipo, abonos, estados y descuento de inventario al entregar.
- Botones de WhatsApp para el cliente y para compartir pedidos con el equipo (sin precios por defecto).
- Gastos ajustados a horno eléctrico (luz, mantenimiento del horno).
- Colores tomados del logo; login con fondo claro para que el logo resalte.
- Respaldo en Excel desde la barra lateral.
- Límite de intentos de acceso.
- `init_db()` compatible con un usuario de base de datos limitado.
