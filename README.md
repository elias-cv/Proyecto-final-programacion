# Sistema de Gestión de Arriendo de Equipamiento Deportivo

Proyecto final de **Programación II — Universidad Católica de Temuco**. Aplicación de escritorio para administrar categorías, equipos y clientes, registrar arriendos, controlar stock y procesar devoluciones.

## 1. Alcance

La aplicación permite:

- CRUD de categorías, equipos y clientes con mensajes claros de error.
- Registro de arriendos solo si hay stock disponible.
- Devolución completa de arriendos activos, con restitución de stock.
- Consulta de equipos disponibles, arriendos activos e historial.
- Dos gráficos Matplotlib generados desde la base de datos.
- Creación de equipos mediante **Factory Method**.

Todo se persiste en SQLite usando SQLAlchemy ORM.

## 2. Clonar, instalar y ejecutar

### 2.1 Requisitos

- Git.
- Python 3.13 o superior.
- Tkinter: viene incluido en la instalación estándar de Python en Windows.
- Recomendado: `uv`. Si no está instalado, ver https://docs.astral.sh/uv/getting-started/installation/

### 2.2 Clonar el repositorio

Desde PowerShell, en una carpeta donde quieras dejar el proyecto:

```powershell
git clone https://github.com/elias-cv/Proyecto-final-programacion.git
cd Proyecto-final-programacion
```

Si quieres indicar la rama explícitamente:

```powershell
git clone -b main https://github.com/elias-cv/Proyecto-final-programacion.git
cd Proyecto-final-programacion
```

Trabaja siempre desde la raíz del proyecto, porque la base `arriendo.db` se crea en esa carpeta.

### 2.3 Opción recomendada: con uv

```powershell
uv --version
uv sync
uv run proyecto-final-programacion
```

### 2.4 Opción alternativa: sin uv

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m proyecto_final_programacion.interfaz
```

Si PowerShell bloquea la activación, ejecutar primero:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 2.5 Primeros pasos

Al abrir la aplicación se crea `arriendo.db` vacía automáticamente. No hay que cargar datos a mano antes de abrirla.

Para probar el sistema, seguir la sección **9. Pruebas mínimas de demostración**: crear categorías, equipos y clientes, registrar un arriendo, devolverlo y revisar los gráficos.

La base se crea porque `main()` llama a `crear_tablas()`, que ejecuta `Base.metadata.create_all(engine)`. Para empezar de cero, cerrar la aplicación y borrar `arriendo.db`; no se genera ningún respaldo ni se cargan datos de ejemplo automáticamente.

Verificación estática:

```powershell
uv run ruff check src
```

## 3. Estructura del proyecto

| Archivo | Responsabilidad |
|---|---|
| `pyproject.toml` | Dependencias, script ejecutable y herramientas de desarrollo |
| `requirements.txt` | Exportación de dependencias de producción |
| `src/proyecto_final_programacion/conexion.py` | `engine` de SQLite y `Session` de SQLAlchemy |
| `src/proyecto_final_programacion/modelos.py` | Entidades, relaciones y restricciones |
| `src/proyecto_final_programacion/crear_tablas.py` | Creación inicial de tablas |
| `src/proyecto_final_programacion/fabrica.py` | Factory Method para crear equipos |
| `src/proyecto_final_programacion/servicios.py` | Reglas de negocio y transacciones |
| `src/proyecto_final_programacion/consultas.py` | Consultas de lectura para tablas y gráficos |
| `src/proyecto_final_programacion/graficos.py` | Construcción de figuras Matplotlib |
| `src/proyecto_final_programacion/interfaz.py` | Ventana Tkinter, pestañas y eventos |


La interfaz nunca escribe SQL directamente: usa `servicios`, `consultas` y `graficos`.

## 4. Modelo de datos

| Entidad | Atributos principales | Relaciones y reglas |
|---|---|---|
| `Categoria` | `id`, `nombre` único, `descripcion` | Una categoría tiene muchos equipos |
| `Equipo` | `id`, `nombre` único, `categoria_id`, `precio_diario`, `stock_total`, `stock_disponible`, `tipo` | Pertenece a una categoría y tiene muchos arriendos. `precio_diario > 0`, `stock_total >= 0`, `0 <= stock_disponible <= stock_total` |
| `Cliente` | `id`, `nombre`, `correo` único, `telefono` | Un cliente puede tener muchos arriendos |
| `Arriendo` | `id`, `equipo_id`, `cliente_id`, `fecha_inicio`, `fecha_fin_prevista`, `cantidad`, `estado`, `fecha_devolucion` | Pertenece a equipo y cliente. `cantidad > 0`, `fecha_fin_prevista >= fecha_inicio`, `estado` es `ACTIVO` o `DEVUELTO` |

Las fechas se guardan como tipo `Date` de SQLAlchemy y se manipulan con `datetime.date`, sin horas. La GUI usa cadenas `AAAA-MM-DD` mediante `isoformat()` y `date.fromisoformat()`.

`categoria` y `tipo` son conceptos distintos:

- `categoria` es la clasificación comercial obligatoria del modelo: por ejemplo, `Fútbol`, `Tenis`, `Golf` o `Fitness`.
- `tipo` identifica la fábrica concreta usada al crear el equipo: `futbol`, `tenis`, `golf` o `fitness`. Es un atributo adicional permitido por el enunciado para integrar Factory Method.

## 5. Reglas de negocio implementadas

- No se permiten nombres vacíos. Los nombres de categorías y equipos son únicos, mientras que el correo de los clientes no puede repetirse.
- No se permite precio menor o igual a cero.
- No se permite stock total negativo.
- El stock disponible siempre se mantiene entre cero y el stock total.
- Al registrar un arriendo se valida equipo, cliente, cantidad positiva y fechas coherentes.
- El descuento de stock y la creación del arriendo ocurren en la misma transacción.
- Al devolver se rechazan arriendos ya devueltos, se restituyen las unidades y se registra `fecha_devolucion` con `date.today()`.
- Al editar un equipo, el stock disponible se recalcula automáticamente: `disponible_nuevo = disponible_actual + (total_nuevo - total_actual)`. Si ese valor es negativo, se rechaza el cambio porque hay unidades arrendadas.
- No se eliminan registros vinculados a arriendos; SQLAlchemy informa la restricción y la GUI muestra el error.

## 6. Factory Method

`fabrica.py` define `EquipoFactory(ABC)` con:

- `_construir(...)`: crea `Equipo` con `stock_disponible = stock_total`.
- `crear(...)`: método abstracto implementado por las subclases.
- `obtener_fabrica(tipo)`: devuelve la fábrica correspondiente y lanza `ValueError("Tipo de equipo no compatible")` si el tipo no existe.

Fábricas concretas:

| `tipo` | Clase |
|---|---|
| `futbol` | `FutbolFactory` |
| `tenis` | `TenisFactory` |
| `golf` | `GolfFactory` |
| `fitness` | `FitnessFactory` |

`servicios.crear_equipo(...)` obtiene la fábrica según el `tipo` elegido en la interfaz y delega en ella la creación del objeto. Así, agregar un nuevo tipo de equipamiento no obliga a modificar la lógica del servicio ni la interfaz, solo a agregar una subclase y su entrada en `obtener_fabrica`.

## 7. Interfaz Tkinter

La ventana principal usa `ttk.Notebook` con cinco pestañas:

| Pestaña | Funcionalidad |
|---|---|
| **Gráficos** | Muestra los dos gráficos y permite actualizarlos manualmente o al cambiar de pestaña |
| **Categorías** | Formulario y tabla con creación, edición y eliminación |
| **Equipos** | Formulario con categoría y tipo, botón para recargar categorías, tabla y edición de stock total |
| **Clientes** | Formulario con placeholders de correo y teléfono, tabla y CRUD |
| **Arriendos** | Combos de equipo/cliente, fechas, cantidad, tablas de activos e historial y botón de devolución |

El contenedor de gráficos tiene scroll vertical porque las barras crecen según la cantidad de categorías o equipos.

## 8. Gráficos Matplotlib

`graficos.py` devuelve objetos `Figure`, no llama a `plt.show()`. `interfaz.py` los inserta con `FigureCanvasTkAgg`.

- **Arriendos por categoría:** cuenta operaciones por categoría, incluidas categorías con cero arriendos mediante `outerjoin`.
- **Equipos con más arriendos:** cuenta operaciones de arriendo, no unidades, según el enunciado.

Ambos usan barras horizontales, altura dinámica, etiquetas de valor y un mensaje “Sin datos” cuando no hay registros.

## 9. Pruebas mínimas de demostración

Secuencia manual sugerida sobre la base vacía:

| Paso | Acción | Resultado esperado |
|---|---|---|
| 1 | Crear la categoría `Fútbol` y un equipo `Balón Fútbol`, tipo `futbol`, con stock total 5 | Stock disponible 5 |
| 2 | Crear un cliente y registrar un arriendo de 2 unidades con fechas `2026-11-28` y `2026-12-05` | Stock disponible 3; arriendo en estado `ACTIVO` |
| 3 | Intentar arrendar 4 unidades adicionales | Operación rechazada; stock disponible sigue en 3 |
| 4 | Devolver el arriendo de 2 unidades | Stock disponible 5; estado `DEVUELTO` |
| 5 | Intentar devolver el mismo arriendo otra vez | Operación rechazada; stock sigue en 5 |
| 6 | Cerrar y reabrir la aplicación, luego abrir **Gráficos** | Datos persistentes; gráficos basados en la base de datos |

Validación adicional del ajuste de stock:

1. Con el arriendo devuelto, editar `Balón Fútbol` y cambiar el stock total a 7: disponible pasa a 7.
2. Registrar otro arriendo de 2 unidades: disponible pasa a 5.
3. Editar el equipo y bajar el stock total a 4: disponible pasa a 2.
4. Intentar bajar el stock total a 1: se rechaza con el mensaje “hay unidades arrendadas”; quedan 4 y 2.
5. Devolver el arriendo: disponible pasa a 4.

Estas son pruebas de demostración manual, no pruebas automatizadas con `pytest`.

## 10. Capturas

Pestaña **Categorías**:

![Pestaña Categorías](capturas/01-categoria.png)

Pestaña **Equipos**:

![Pestaña Equipos](capturas/02-equipo.png)

Pestaña **Clientes**:

![Pestaña Clientes](capturas/03-cliente.png)

Pestaña **Arriendos**:

![Pestaña Arriendos](capturas/04-arriendo.png)

Pestaña **Devolución**:

![Pestaña Devolución](capturas/05-devolucion-1.png)

![Pestaña Devolución](capturas/06-devolucion-2.png)


Pestaña **Error de stock insuficiente**:

![Pestaña Arriendo con Error](capturas/07-error-stock.png)

Pestaña **Graficos**:

![Pestaña Gráficos](capturas/08-graficos.png)


## 11. Fuentes consultadas

| Fuente | Uso en el proyecto |
|---|---|
| [Documentación oficial de Tkinter](https://docs.python.org/3/library/tkinter.html) | Ventana raíz, `StringVar`, `messagebox` y ciclo de eventos |
| [Documentación oficial de tkinter.ttk](https://docs.python.org/3/library/tkinter.ttk.html) | `Notebook`, `Treeview`, `Combobox`, `LabelFrame`, eventos y estilos |
| [Matplotlib: Backends](https://matplotlib.org/stable/users/explain/figure/backends.html) | Uso del backend `TkAgg` para incrustar gráficos |
| [Matplotlib: Figure API](https://matplotlib.org/stable/api/figure_api.html) | Creación de `Figure` y ejes sin abrir ventanas externas |
| [SQLAlchemy ORM Quickstart](https://docs.sqlalchemy.org/en/20/orm/quickstart.html) | Modelos declarativos, sesiones, relaciones y transacciones |
| [Refactoring Guru: Factory Method](https://refactoring.guru/es/design-patterns/factory-method) | Justificación del patrón creacional y separación entre creador y productos |
| [Instalación de uv](https://docs.astral.sh/uv/getting-started/installation/) | Instalación de la herramienta usada para sincronizar dependencias y ejecutar el proyecto |

## 12. Decisiones de entrega

- No se incluyen datos de ejemplo fijos: la base se genera vacía y el usuario carga los datos durante la demostración.
- No se incluyen carpetas `__pycache__` en la entrega.